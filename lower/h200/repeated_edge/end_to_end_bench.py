"""Matched local end-to-end test of the v3 source/replay changes."""
import argparse, gzip, hashlib, json, shutil, subprocess, tempfile, time
from pathlib import Path
import benchmark as B
from replay_bench import fast

def run(tools, root, optimized, limit):
    root.mkdir();src=root/'sources';src.mkdir()
    ids=sorted({j[0] for p in (0,1,38) for j in B.R.PAIRS[p][1]})
    model=B.ROOT.parents[1]/'data/family-wave/strip/gpu/pipeline/model'
    control=model.with_name('control')
    start=time.perf_counter()
    if optimized:
        proc=subprocess.Popen([str(tools/'stream'),str(model),str(control),str(src/'g')],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
        try:
            if proc.stdout.readline().strip()!='READY':raise RuntimeError('startup')
            proc.stdin.write(' '.join(map(str,ids))+'\n');proc.stdin.flush()
            if proc.stdout.readline().strip()!=f'DONE {len(ids)}':raise RuntimeError('request')
            proc.stdin.close();proc.wait(timeout=120)
            if proc.returncode:raise RuntimeError('generator')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
            proc.stdout.close()
    else:
        B.command([tools/'generate',model,control,src/'g',*ids],
                  stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=120)
    gen=time.perf_counter()-start
    base_path=B.ROOT/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz'
    with gzip.open(base_path,'rt') as f:base={bytes.fromhex(l.split('\t')[1]) for l in f}
    original=set(base);details=[];union=set()
    with fast(optimized):
        for pair in (0,1,38):
            d=root/f'pair-{pair:02}';t=time.perf_counter()
            B.stage.prepare(pair,d,src,limit,B.SOURCE_HASHES)
            prep=time.perf_counter()-t;t=time.perf_counter()
            hits=[]
            for bank in range(2):
                h=d/f'bank{bank}.hits'
                B.command([tools/'replay-cpu',d/'input.bin',bank,d/f'bank{bank}.tokens',h],
                          stderr=subprocess.DEVNULL,timeout=120)
                hits.append(h)
            scan=time.perf_counter()-t
            keys,report=B.verify_pair(pair,d,hits,base);union.update(keys)
            details.append(dict(pair=pair,prepare_s=prep,scan_s=scan,**report))
    digest=hashlib.sha256(b''.join(sorted(union))).hexdigest()
    return dict(seconds=time.perf_counter()-start,generation_s=gen,unique=len(union),
                fresh=len(union-original),union_sha256=digest,pairs=details)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--cycles',type=int,default=2);p.add_argument('--limit',type=int,default=1000000)
    a=p.parse_args()
    if a.cycles<1 or a.limit<1:p.error('positive bounded cycles and limit required')
    runs=[]
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp);tools=root/'tools';tools.mkdir()
        compile_s=B.compile_tools(tools,False)
        src=tools/'generator-source';shutil.copyfile(B.HERE/'source_stream.cpp',src/'source_stream.cpp')
        t=time.perf_counter()
        B.command(['c++','-O3','-std=c++17','-pthread','-I',B.ROOT,src/'source_stream.cpp','-o',tools/'stream'])
        compile_s+=time.perf_counter()-t
        for cycle in range(a.cycles):
            for opt in ([False,True] if cycle%2==0 else [True,False]):
                dest=root/f'run-{cycle}-{int(opt)}'
                result=run(tools,dest,opt,a.limit)
                runs.append(dict(cycle=cycle,mode='v3' if opt else 'v2',**result))
                shutil.rmtree(dest)
    assert len({r['union_sha256'] for r in runs})==1
    a.output.write_text(json.dumps(dict(device='CPU',limit=a.limit,compile_s=compile_s,
        scope='Matched 3-pair source generation, CPU scanning, dual replay and export; compilation excluded from mode times',
        runs=runs),indent=2)+'\n')
    print(json.dumps([{k:r[k] for k in ('cycle','mode','seconds','generation_s','unique')} for r in runs],indent=2))
if __name__=='__main__':main()
