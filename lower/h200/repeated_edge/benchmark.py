"""Bounded cold/warm serial vs producer/consumer benchmark. Never provisions hardware."""
import argparse, csv, gzip, hashlib, json, resource, subprocess, time, signal, statistics, threading, platform, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import producer as R
import stage

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SOURCE_HASHES=json.loads((HERE/'source-plan-v2.json').read_text())['sha256']

def command(args, **kw):
    return subprocess.run(list(map(str,args)),check=True,**kw)

def compile_tools(d, cuda):
    t=time.perf_counter()
    command(['c++','-O3','-std=c++17',HERE/'scan.cpp','-o',d/'reference'])
    command(['c++','-x','c++','-O3','-std=c++17',HERE/'scan_replay.cu','-o',d/'replay-cpu'])
    if cuda:
        command(['nvcc','-O3','--expt-relaxed-constexpr','-arch=sm_86',
                 HERE/'scan_replay.cu','-o',d/'replay-gpu'])
    # Isolate the deterministic tie-break. The shared historical generator
    # retains its original ordering and its archived hashes.
    src=d/'generator-source';src.mkdir()
    for name in ('family_wave_free_paths.cpp','family_wave_many.cpp','six_lifted_shell.cpp'):
        shutil.copyfile(ROOT/name,src/name)
    path=src/'six_lifted_shell.cpp'
    text=path.read_text();old='sort(tmp.begin(),tmp.end(),lessKey);'
    assert text.count(old)==1
    text=text.replace(old,'''sort(tmp.begin(),tmp.end(),[](const Lift& a,const Lift& b){
                if(lessKey(a,b))return true;
                if(lessKey(b,a))return false;
                return a.word<b.word;
            });''')
    path.write_text(text)
    command(['c++','-O3','-std=c++17','-pthread','-I',ROOT,
             src/'family_wave_free_paths.cpp','-o',d/'generate'])
    return time.perf_counter()-t

def prepare_pair(pair, fast_setup=False):
    """Immutable-by-convention inputs shared by scans of the same frozen pair."""
    _, jobs, _, key = R.PAIRS[pair]
    bodies = R.bodies(bytes.fromhex(key), 20261231 + pair)
    if fast_setup:
        from fast_setup import setup_job
    else:
        setup_job = R.setup_job
    return pair, bodies, tuple(setup_job(j, bodies) for j in jobs)


def verify_pair(pair, d, hits, baseline, dual=None, chunk_play=False, prepared=None):
    start=time.perf_counter()
    play=R.play
    if chunk_play:
        from chunk_play import play_chunks
        play=play_chunks
    edge,jobs,sides,key=R.PAIRS[pair]
    if prepared is None:
        _, bs, details = prepare_pair(pair)
    else:
        prepared_pair, bs, details = prepared
        if prepared_pair != pair:
            raise ValueError('prepared pair mismatch')
    corners={v:k for v,k in R.CORNERS.items()}
    masks=[bytearray(4096*1440) for _ in range(2)]
    records={}
    for file in hits:
        for line in file.read_text().splitlines():
            j,tok,k,c=map(int,line.split());idx,lane,tr=jobs[j]
            a,h,targets,rows,q,tind=details[j]
            tail=R.END.path(81*c+tind)
            frame,orig,word=R.fold(tok,a,lane,tail)
            assert play(R.frames[frame],orig)[24:36]==q
            pos=play(R.frames[frame],orig+[a]+tail)
            assert play(R.frames[frame],word)==pos and pos[24:]==rows[k]
            p,col=R.ACTIONS[h];y=R.step(col,R.step(pos,p))
            b,body=targets[k];assert y[24:]==body
            if len(word)>23:continue
            answer=R.rename(p,R.undo(word))
            if dual is None:R.check(y,answer)
            else:dual.add(y,answer)
            corner=R.CORNERS[y[:24]];key2=(b,corner,j)
            value=(len(answer),''.join(f'{m:x}' for m in answer),y.hex(),idx,tok,c)
            records[key2]=min(records.get(key2,(999,)),value)
    if dual is not None:dual.verify()
    replay_done=time.perf_counter()
    keys=set()
    with gzip.open(d/'verified.tsv.gz','wt',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('body corner bank length solution position source token core'.split())
        for (b,c,j),v in sorted(records.items()):
            masks[j][b*1440+c//8]|=1<<(c%8);keys.add(bytes.fromhex(v[2]))
            w.writerow((b,c,j,*v))
    for j,m in enumerate(masks):(d/f'bank{j}.mask.gz').write_bytes(gzip.compress(m,mtime=0))
    fresh=len(keys-baseline); overlap=len(keys&baseline);baseline.update(keys)
    return keys,dict(seconds=time.perf_counter()-start,replay_s=replay_done-start,
                     export_dedup_s=time.perf_counter()-replay_done,positions=len(keys),fresh=fresh,
                     overlap=overlap,mask_sha256=[hashlib.sha256(m).hexdigest() for m in masks])

def generation(d, ids, exe, model, control, archived):
    d.mkdir()
    if archived:
        for i in ids:(d/f'g{i}.right').symlink_to((archived/f'g{i}.right').resolve())
        return None,None
    log=(d/'generate.log').open('w')
    p=subprocess.Popen([str(exe),str(model),str(control),str(d/'g'),*map(str,ids)],
                       stdout=subprocess.DEVNULL,stderr=log)
    return p,log

def ready(proc, directory, ids, deadline):
    if proc is None:return
    while True:
        text=(directory/'generate.log').read_text()
        if all(f'group {i} left ' in text and (directory/f'g{i}.right').exists() and (directory/f'g{i}.right').stat().st_size==8*R.BY_ID[i]['count'] for i in ids):return
        if proc.poll() is not None:
            if proc.returncode:raise RuntimeError('generation failed')
            raise RuntimeError('missing generation marker')
        if time.monotonic()>deadline:raise TimeoutError('generation')
        time.sleep(.1)

def dense_control(directory):
    # Compare actual frozen stripe masks in their common full-site coordinates.
    base=ROOT/'results/global-checker-stripe-audit-v1/full'
    t=time.perf_counter();rows=[]
    for p in sorted(base.glob('dense-*-producer0.bin.gz')):
        prefix=p.name.removesuffix('-producer0.bin.gz')
        masks=[int.from_bytes(gzip.decompress((base/(prefix+'-'+tag+'.bin.gz')).read_bytes()),'little')
               for tag in ('side0','side1','producer0','producer1')]
        a,b,c,d=masks
        union=a|b|c|d
        assert (union|c|d)==union and (b|a|d|c)==union
        rows.append(dict(stripe=prefix,packed=(a|b).bit_count(),producer=(c|d).bit_count(),
                         fresh=((c|d)&~(a|b)).bit_count(),repeat_gain=0,
                         union=union.bit_count(),sha256=hashlib.sha256(
                             union.to_bytes(len(gzip.decompress(p.read_bytes())),'little')).hexdigest()))
    return dict(seconds=time.perf_counter()-t,stripes=rows,
                scope='frozen dense stripe mask merge only; no new search or global credit')

def run_mode(mode, pairs, root, tools, args, baseline):
    start=time.perf_counter();root.mkdir()
    ids=sorted({j[0] for p in pairs for j in R.PAIRS[p][1]})
    proc,log=generation(root/'sources',ids,tools/'generate',args.model,args.control,args.archived)
    generation_timing={}
    def wait_generation():
        proc.wait()
        generation_timing['wall_s']=time.perf_counter()-start
    watcher=None
    if proc:
        watcher=threading.Thread(target=wait_generation,daemon=True);watcher.start()
    try:
        deadline=time.monotonic()+args.timeout
        reports={}; union=set(); pending=[]
        scanner=tools/('replay-gpu' if args.cuda else 'replay-cpu')
        def prepare_scan(pair):
            d=root/f'pair-{pair:02}';pstart=time.perf_counter()
            ready(proc,root/'sources',[j[0] for j in R.PAIRS[pair][1]],deadline)
            prep=stage.prepare(pair,d,root/'sources',args.limit,SOURCE_HASHES)
            ready_s=time.perf_counter()-pstart
            t=time.perf_counter();hits=[]
            for j in range(2):
                h=d/f'bank{j}.hits'
                with (d/f'bank{j}.device.log').open('w') as log:
                    command([scanner,d/'input.bin',j,d/f'bank{j}.tokens',h],stderr=log,timeout=args.timeout)
                hits.append(h)
            device=[]
            for j in range(2):
                for line in (d/f'bank{j}.device.log').read_text().splitlines():
                    if line.startswith('device_scan_ms '):device.append(line)
            return d,hits,dict(prepare_and_wait_s=ready_s,scan_s=time.perf_counter()-t,device=device)
        # The GPU scanner is serial. Verification of an earlier pair can overlap
        # generation and the next scan. Bound CPU verification to one worker.
        with ThreadPoolExecutor(max_workers=1) as pool:
            for pair in pairs:
                d,hits,timing=prepare_scan(pair)
                if mode=='serial':
                    keys,v=verify_pair(pair,d,hits,baseline,chunk_play=args.chunk_play)
                    union.update(keys);reports[str(pair)]={**timing,**v}
                else:
                    pending.append((pair,timing,pool.submit(
                        verify_pair,pair,d,hits,set(),None,args.chunk_play)))
            for pair,timing,future in pending:
                keys,v=future.result();fresh=len(keys-baseline);overlap=len(keys&baseline)
                baseline.update(keys);union.update(keys)
                reports[str(pair)]={**timing,**v,'fresh':fresh,'overlap':overlap}
        if proc:
            proc.wait(timeout=max(1,deadline-time.monotonic()))
            if proc.returncode:raise RuntimeError('generation failed')
            log.close()
            for i in ids:
                assert R.sha(root/'sources'/f'g{i}.right')==SOURCE_HASHES[str(i)]
                (root/'sources'/f'g{i}.left').unlink()
        # Deliberate replay of the same fully verified union has zero marginal gain.
        assert not union-baseline
        reverse=set()
        for pair in reversed(pairs):
            d=root/f'pair-{pair:02}'
            with gzip.open(d/'verified.tsv.gz','rt') as f:
                reverse.update(bytes.fromhex(row['position']) for row in csv.DictReader(f,delimiter='\t'))
        assert reverse==union and len(reverse-union)==0
        digest=hashlib.sha256(b''.join(sorted(union))).hexdigest()
        if watcher:watcher.join(timeout=5)
        return dict(seconds=time.perf_counter()-start,generation=generation_timing,pairs=reports,unique=len(union),
                    union_sha256=digest,repeat_gain=0,source_count=len(ids))
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
        if log and not log.closed:log.close()

def oracle(tools, root, source, cuda, pairs):
    """Check both scanners on a fixed real prefix before measuring either mode."""
    t=time.perf_counter()
    results=[]
    for pair in sorted({0,*pairs}):
        d=root/f'oracle-{pair:02}'
        stage.prepare(pair,d,source,100000,SOURCE_HASHES)
        with (d/'reference.txt').open('w') as out:
            command([tools/'reference',d/'input.bin',d/'bank0.tokens',d/'bank1.tokens'],stdout=out)
        scanner=tools/('replay-gpu' if cuda else 'replay-cpu')
        for j in range(2):
            command([scanner,d/'input.bin',j,d/f'bank{j}.tokens',d/f'bank{j}.hits'])
        actual=sorted(l for j in range(2) for l in (d/f'bank{j}.hits').read_text().splitlines())
        expected=sorted((d/'reference.txt').read_text().splitlines())
        if actual!=expected:raise ValueError('oracle mismatch')
        results.append(dict(pair=pair,tokens_per_bank=100000,hits=len(actual),
                            sha256=hashlib.sha256(('\n'.join(actual)).encode()).hexdigest()))
    return dict(pairs=results,seconds=time.perf_counter()-t)

def gpu_monitor(root):
    log=(root/'gpu-usage.csv').open('w')
    proc=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,utilization.gpu,memory.used',
                           '--format=csv,noheader,nounits','-lms','100'],stdout=log,
                          stderr=subprocess.DEVNULL)
    return proc,log

def monitor_result(proc,log,root):
    proc.terminate();proc.wait();log.close()
    samples=[]
    for line in (root/'gpu-usage.csv').read_text().splitlines():
        try:
            a,b=line.split(',')[-2:];samples.append((int(a),int(b)))
        except ValueError:pass
    return dict(samples=len(samples),mean_pct=statistics.mean(x[0] for x in samples) if samples else None,
                peak_pct=max((x[0] for x in samples),default=None),
                peak_mib=max((x[1] for x in samples),default=None),
                fraction_ge_90=sum(x[0]>=90 for x in samples)/len(samples) if samples else None)

def expired(*_):raise TimeoutError('benchmark wall-clock limit')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('--cuda',action='store_true')
    p.add_argument('--archived',type=Path,help='CPU preflight only; excludes source generation')
    p.add_argument('--chunk-play',action='store_true',
                   help='compose three native turns during witness reconstruction')
    p.add_argument('--model',type=Path,default=ROOT.parents[1]/'data/family-wave/strip/gpu/pipeline/model')
    p.add_argument('--control',type=Path,default=ROOT.parents[1]/'data/family-wave/strip/gpu/pipeline/control')
    p.add_argument('--pairs',type=int,nargs='+',default=[0,2])
    p.add_argument('--limit',type=int,default=100000,help='tokens per bank; 0 means full')
    p.add_argument('--timeout',type=int,default=600)
    a=p.parse_args()
    if len(set(a.pairs))!=len(a.pairs) or any(i not in range(48) for i in a.pairs):p.error('invalid pairs')
    if any(str(j[0]) not in SOURCE_HASHES for i in set(a.pairs)|{0} for j in R.PAIRS[i][1]):p.error('pair lacks a pinned v2 source')
    if a.cuda and a.archived:p.error('GPU end-to-end requires source generation')
    signal.signal(signal.SIGALRM,expired);signal.alarm(a.timeout)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    cold=time.perf_counter();compile_s=compile_tools(out,a.cuda)
    baseline_path=ROOT/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz'
    with gzip.open(baseline_path,'rt') as f:base={bytes.fromhex(l.split('\t')[1]) for l in f}
    pre=out/'oracle-sources'
    ids=sorted({j[0] for p in {0,*a.pairs} for j in R.PAIRS[p][1]})
    proc,log=generation(pre,ids,out/'generate',a.model,a.control,a.archived)
    try:
        ready(proc,pre,ids,time.monotonic()+a.timeout)
        if proc:
            proc.wait(timeout=a.timeout)
            if proc.returncode:raise RuntimeError('oracle generation failed')
        preflight=oracle(out,out,pre,a.cuda,a.pairs)
        if proc:
            for i in ids:(pre/f'g{i}.left').unlink()
    finally:
        if proc and proc.poll() is None:proc.kill();proc.wait()
        if log and not log.closed:log.close()
    reports={};usage=None
    monitor=gpu_monitor(out) if a.cuda else None
    try:
        for mode in ['serial','pipeline']:
            reports[mode]=run_mode(mode,a.pairs,out/mode,out,a,set(base))
    finally:
        if monitor:usage=monitor_result(*monitor,out)
    assert reports['serial']['union_sha256']==reports['pipeline']['union_sha256']
    from copy import copy
    warm=copy(a);warm.archived=out/'pipeline'/'sources'
    reports['warm']=run_mode('pipeline',a.pairs,out/'warm',out,warm,set(base))
    assert reports['warm']['union_sha256']==reports['pipeline']['union_sha256']
    report=dict(device='CUDA' if a.cuda else 'CPU',platform=platform.platform(),compile_s=compile_s,limit=a.limit,
                pairs=a.pairs,baseline_count=len(base),baseline_sha256=R.sha(baseline_path),
                generation='archived, excluded' if a.archived else 'regenerated and hash checked',
                oracle=preflight,gpu_usage=usage,
                modes=reports,dense_control=dense_control(out),
                peak_host_rss_platform_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                total_s=time.perf_counter()-cold)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    signal.alarm(0)
    print(json.dumps({k:v for k,v in report.items() if k not in ('modes','dense_control')},indent=2))

if __name__=='__main__':main()
