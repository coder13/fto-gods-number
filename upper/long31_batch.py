"""Size or run exact 0..7 detour passes on complete long shape/label cells.

Run from the prepared data directory with a NEW scratch directory.
No network, cloud or provisioning operations. Unresolved rows are retained.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import time

import long31 as core

SRC = core.HERE
DATA = SRC/'results/long31'
DB = 'open-orbit9-repeat-away-counts16-96.bin'
GIB = 1 << 30


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = sha256()
    with open(path,'rb') as src:
        for block in iter(lambda: src.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def inputs(words):
    manifest = {}
    for kind in ('inputs','detours'):
        for line in (DATA/f'long31-{kind}.sha256').read_text().splitlines():
            value, name = line.split()
            manifest[name] = value
    for name in (DB, 'anchors.bin','relative.bin','near5.bin','far5.bin',
                 'orbit-jumps9.bin','words.bin'):
        require(digest(words if name=='words.bin' else name)==manifest[name],
                'unexpected input '+name)


def cells(shapes,labels):
    with redirect_stdout(io.StringIO()):
        _, tails, _, _ = core.profiles(DATA,core.previous()[-1])
    return {s:{j:tails[s,j][0] for j in labels} for s in shapes}


def check_front(line,s,counts):
    n = sum(counts.values())
    m = re.fullmatch(rf'shape {s} keys 0 369600 rows {n} offsets (\d+) scalar (\d+)(.*)',
                     line.strip())
    require(m and int(m[1])==sum(core.WEIGHT[j]//36 for j in counts) and int(m[2])>0,
            f'shape {s} unexpected row count or offsets')
    require(m[3]==''.join(f' label {j} {counts[j]}' for j in sorted(counts)),
            f'shape {s} label counts differ')


def check_audit(lines,s,counts):
    expected=[f'scalar {s} {sum(counts.values())}']
    expected.extend(x for x in core.read(DATA,'bases') if x.startswith(f'corners {s} ')
                    and int(x.split()[2]) in counts)
    require(len(expected)==1+len(counts) and expected==lines,
            f'shape {s} scalar histogram mismatch')


def check_stages(lines,counts,hits):
    """Count the corners still missing per physical base after each depth."""
    bases=sum(core.WEIGHT[j]//36 for j in counts)*369600
    remaining=sum(counts.values())
    require(len(lines)==8,'stage count')
    hist=[]
    for d,line in enumerate(lines):
        words=line.split()
        require(words[:2]==['remaining',str(d)],'stage order')
        freq={int(k):int(n) for k,n in (v.split('=') for v in words[2:])}
        require(len(freq)==len(words)-2 and sum(freq.values())==bases and min(freq)>=0
                and max(freq)<=11520 and min(freq.values())>0,'base histogram')
        remaining-=hits[d] if d<len(hits) else 0
        require(sum(k*v for k,v in freq.items())==remaining,'missing corner total')
        hist.append(freq)
    return hist


def check_gpu(line,s,n,depth=7):
    m = re.fullmatch(rf'shape {s} input {n} open (\d+) depth ([\d ]+) seconds [0-9.e+-]+',
                     line.strip())
    require(m, f'shape {s} missing GPU report')
    hits = list(map(int,m[2].split()))
    require(len(hits)==depth+1 and hits[0]==0 and sum(hits)+int(m[1])==n,
            f'shape {s} inconsistent detour hits')
    return int(m[1]),hits


def check_replay(line,n,left):
    m = re.fullmatch(rf'initial {n} verified {n-left} remaining {left} lengths \[([\d, ]+)\]',
                     line.strip())
    require(m, 'Rust replay totals differ')
    hist = list(map(int,m[1].split(', ')))
    require(len(hist)==23 and sum(hist)+left==n, 'word lengths differ')
    return hist


def check_file(path,s,n):
    with open(path,'rb') as f:
        hdr = struct.unpack('<6I',f.read(24))
    require(hdr==(0x31465242,s,0,369600,22,n) and path.stat().st_size==672+8*n,
            'malformed frontier '+str(path))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--labels',nargs='+',type=int,choices=(17,21,23),default=[23])
    p.add_argument('--shapes',nargs='+',type=int,choices=core.SHAPES,default=core.SHAPES)
    p.add_argument('--batch',type=int,choices=range(1,16),default=1,
                   help='shapes resident per CUDA process')
    p.add_argument('--through',type=int,choices=range(1,8),default=7)
    p.add_argument('--words',type=Path,default=Path('trace16/words.bin'))
    p.add_argument('--centres',type=Path,default=Path('centres.bin'))
    p.add_argument('--anchors',type=Path,default=SRC/'target/release/anchors')
    p.add_argument('--arch',default='sm_90')
    p.add_argument('--build-threads',type=int,default=10)
    p.add_argument('--replay-threads',type=int,default=12)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--plan',action='store_true')
    mode.add_argument('--run',type=Path,help='fresh directory on scratch NVMe')
    a=p.parse_args()
    require(__debug__, 'enable assertions')
    for values in (a.shapes,a.labels):
        require(len(set(values))==len(values), 'duplicate label or shape')
    require(min(a.build_threads,a.replay_threads)>0, 'invalid CPU thread count')
    costs=cells(a.shapes,a.labels)
    size={s:sum(group.values()) for s,group in costs.items()}
    batches=[a.shapes[i:i+a.batch] for i in range(0,len(a.shapes),a.batch)]
    total=sum(size.values())
    scratch=24*total+128*(1<<20)
    peak=max(sum(size[s] for s in batch) for batch in batches)
    print('labels',*a.labels,'rows',total,'scratch_ceiling_bytes_for_rows_and_logs',scratch)
    for batch in batches:
        print('shapes', *batch, 'device_queue_bytes',8*sum(size[s] for s in batch))
    print(f'peak queue {8*peak/GIB:.3f} GiB plus tables, CUDA and 1 GiB reserve',flush=True)
    if a.plan:
        return
    inputs(a.words)
    require(digest(a.centres)+'  centres.bin' in (DATA/'long31-inputs.sha256').read_text().splitlines(),
            'unexpected centres map')
    require(a.anchors.is_file(),'supply the built anchors executable')
    out=a.run.resolve()
    out.mkdir(mode=0o700)
    require(shutil.disk_usage(out).free>=scratch, 'not enough scratch space')
    front=out/'front'
    audit=out/'audit'
    gpu=out/'resident'
    for name,exe in [('front',front),('audit',audit)]:
        subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-march=native',
                        '-fopenmp',SRC/f'long31_{name}.cpp','-o',exe],check=True)
    subprocess.run(['nvcc','-std=c++17','-O3','-arch='+a.arch,SRC/'long31_resident.cu',
                    '-o',gpu],check=True)

    def file(s,ext=''):
        return out/f's{s}.brf{ext}'

    def logged(cmd,log,**env):
        start=time.monotonic()
        with log.open('x') as f:
            subprocess.run(list(map(str,cmd)),check=True,stdout=f,stderr=subprocess.STDOUT,
                           env=dict(os.environ,**env))
        seconds=time.monotonic()-start
        print(log.name,f'{seconds:.3f}s',flush=True)
        return log.read_text().splitlines(),seconds

    def emit(s):
        log,elapsed=logged([front,a.words,DB,s,0,369600,file(s),*a.labels],
                           out/f's{s}.front',OMP_NUM_THREADS=str(a.build_threads))
        check_front(log[-1],s,costs[s])
        check_file(file(s),s,size[s])
        return elapsed

    def run_batch(batch,jobs):
        for s in batch:
            jobs[s].result()
        log,elapsed=logged([gpu,a.words,a.through,*(file(s) for s in batch)],out/f'b{batch[0]}.gpu')
        lines=[x for x in log if x.startswith('shape ')]
        require(len(lines)==len(batch),'incomplete CUDA batch')
        results={}
        for line,s in zip(lines,batch):
            results[s]=check_gpu(line,s,size[s],a.through)
            check_file(file(s,'.end'),s,results[s][0])
            require(file(s,'.bin').stat().st_size==8*size[s],'trace size mismatch')
        return results,elapsed

    def replay(s,job):
        (left,hits)=job.result()[0][s]
        trace=[file(s),file(s,'.end'),file(s,'.bin')]
        audit_lines,elapsed_audit=logged([audit,a.words,a.centres,file(s),*a.labels,
                                          '--stages',file(s,'.bin')],out/f's{s}.audit',
                                         OMP_NUM_THREADS=str(a.replay_threads))
        check_audit(audit_lines[:-8],s,costs[s])
        hist=check_stages(audit_lines[-8:],costs[s],hits)
        log,elapsed=logged([a.anchors,'--repair-replay',a.words,*trace,'--ordered'],
                           out/f's{s}.replay',RAYON_NUM_THREADS=str(a.replay_threads))
        lengths=check_replay(log[-1],size[s],left)
        record=dict(shape=s,labels=costs[s],rows=size[s],remaining=left,hits=hits,
                    lengths=lengths,sha256={x.name:digest(x) for x in trace},
                    replay_seconds=elapsed,audit_seconds=elapsed_audit,front_seconds=builders[s].result(),
                    peak_corners=[max(h) for h in hist[:a.through+1]])
        (out/f's{s}.json').write_text(json.dumps(record,indent=2)+'\n')
        print('shape',s,'verified',size[s]-left,'remaining',left,'peak',max(hist[-1]),flush=True)
        return record

    start=time.monotonic()
    # A worker waits only for an earlier stage. Failed stages produce no
    # summary. Retain all partial files so completed slices can be audited.
    with ThreadPoolExecutor(1) as build, ThreadPoolExecutor(1) as device, \
            ThreadPoolExecutor(1) as verify:
        builders={s:build.submit(emit,s) for s in a.shapes}
        gpu_jobs=[device.submit(run_batch,batch,builders) for batch in batches]
        replays=[verify.submit(replay,s,job) for batch,job in zip(batches,gpu_jobs)
                 for s in batch]
        try:
            runs=[task.result() for task in replays]
        except BaseException:
            for task in [*builders.values(),*gpu_jobs,*replays]:
                task.cancel()
            raise
    left=sum(r['remaining'] for r in runs)
    summary=dict(rows=total,verified=total-left,remaining=left,seconds=time.monotonic()-start,
                 device_seconds=[job.result()[1] for job in gpu_jobs],runs=runs)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('rows',total,'verified',total-left,'remaining',left)


if __name__=='__main__':
    main()
