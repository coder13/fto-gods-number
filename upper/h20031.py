"""Measure the cost of GPU residency for the mixed 31-turn pilot on an existing machine.

No provisioning, network transfers or shutdown. Run in a checked-out repository.
The 27,734-base input is a fixed comparison, never a global certificate.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from threading import Lock
import time

U = Path(__file__).resolve().parent
LOGS = U / 'results' / 'mixed31'
GIB = 1 << 30
COUNTS = 'open-orbit9-repeat-away-counts16-96.bin'
PARTIAL = [(22, 0, 2), (22, 24, 25), (21, 1, 2)]
NINE = [(22, 0, 14), (22, 14, 27)]
FULL = NINE + [(21, 0, 5), (21, 5, 27)]
CORNERS = 27_734 * 960


def expect(ok, message):
    if not ok:
        raise RuntimeError(message)


def footprint(profile, stride):
    rows = (LOGS / 'finish31-plan.log').read_text()
    full = {int(g): int(b) for g, b in re.findall(r'\bg(\d+) (\d+)', rows)}
    expect(set(full) == {8, 16, 32, 64}, 'incomplete plan')
    stripes = re.findall(r'^plan (\d+) shape (\d+) rows (\d+) bytes (\d+)$', rows, re.M)
    expect(len(stripes) == 39 and sum(int(x[3]) for x in stripes) == full[8], 'bad sizes')
    if profile == 'full':
        n, payload = 39, full[stride]
    elif profile == 'nine':
        n, payload = 27, sum(int(z) for b, _, _, z in stripes if b == '22')
    elif profile == 'partial':
        # Larger strides have smaller or equal directories.
        n, payload = 4, sum(int(z) for b, s, _, z in stripes
                            if any(int(b) == k and lo <= int(s) < hi for k, lo, hi in PARTIAL))
    else:
        n, payload = 0, 0
    # Exact allocation of the CUDA score path on the committed pilot, plus
    # each stripe's descriptors, two padding words and payload.
    base = 833_061_864
    return dict(payload=payload, stripes=n, gpu_bytes=base+payload+n*(16*369_600+8),
                scratch_bytes=payload+n*(16*369_600+56)+2*GIB)


def digest(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for buf in iter(lambda: f.read(8 << 20), b''):
            h.update(buf)
    return h.hexdigest()


def analyse(log, prepare, prefix=''):
    rows = re.findall('^'+prefix+r'stride (\d+) cache queries (\d+) trials (\d+) seconds ([0-9.e+-]+) ', log, re.M)
    expect(rows and rows[0][0]=='0' and f'corners {CORNERS} mismatches 0' in log, 'GPU check failed')
    old = float(rows[0][3])/int(rows[0][2])
    result = dict(score_seconds=old, cache_queries=0)
    if len(rows) == 1:
        return result
    expect(len(rows)==2 and (prefix or int(rows[1][1])>0), 'no requests used the resident tables')
    new = float(rows[1][3])/int(rows[1][2])
    loading, = re.findall(r'^loaded .* bytes seconds ([0-9.e+-]+)$',log,re.M)
    load = float(loading)
    saved = old-new if int(rows[1][1]) else 0
    result.update(cached_seconds=new, cache_queries=int(rows[1][1]), speedup=old/new,
                  load_seconds=load, prepare_seconds=prepare,
                  batches_to_recover_load=math.ceil(load/saved) if saved>0 else None,
                  batches_to_recover_all=math.ceil((load+prepare)/saved) if saved>0 else None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile', choices=('scores', 'partial', 'nine', 'full'))
    parser.add_argument('--plan', action='store_true', help='only print exact or conservative sizes')
    parser.add_argument('--data', type=Path, default=U.parent/'data/upper')
    parser.add_argument('--work', type=Path, help='new working directory on scratch NVMe')
    parser.add_argument('--words', type=Path, help='verified ORW1 words.bin')
    parser.add_argument('--stride', type=int, choices=(8,16,32,64), default=8)
    parser.add_argument('--trials', type=int, default=7)
    parser.add_argument('--threads', type=int, default=min(24, os.cpu_count() or 1))
    parser.add_argument('--arch', default='sm_90')
    parser.add_argument('--bin', type=Path, help='directory with already compiled tools')
    parser.add_argument('--reference', type=Path,
                        help='reuse the fixed CPU trial from a previous directory, rechecking its digests')
    parser.add_argument('--reuse-nine', type=Path,
                        help='for full, reuse and reverify the 27 panels in a previous nine run')
    parser.add_argument('--reserve-mib', type=int, default=1024,
                        help='keep this much free beyond explicit CUDA allocations')
    parser.add_argument('--wait-memory', type=int, default=0,
                        help='seconds to wait at each memory gate on a shared machine')
    opts = parser.parse_args()
    plan = footprint(opts.profile, opts.stride)
    print(json.dumps(plan),flush=True)
    if opts.plan:
        return
    expect(opts.work and opts.threads>=2 and opts.trials>0,'need --work, at least two threads and positive trials')
    expect(not opts.reuse_nine or opts.profile=='full', '--reuse-nine only applies to full')
    work = opts.work.resolve()
    work.mkdir(parents=True)
    data = opts.data.resolve()
    table = work/'table'
    table.mkdir()
    start = time.monotonic()
    print_lock = Lock()
    def progress(*fields):
        with print_lock:
            print(*fields, flush=True)

    def run(name, args, threads=1, stdout=None):
        t = time.monotonic()
        env = dict(os.environ, OMP_NUM_THREADS=str(threads), RAYON_NUM_THREADS=str(threads),
                   OPENBLAS_NUM_THREADS='1')
        progress('start', name)
        with (work/(name+'.log')).open('xb') as log:
            if stdout is None:
                subprocess.run(args,cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
            else:
                with (work/stdout).open('xb') as out:
                    subprocess.run(args,cwd=work,env=env,stdout=out,stderr=log,check=True)
        progress('passed',name,round(time.monotonic()-t,3),'seconds')

    derive = sum(size for name, size in [('short.bin',2063846400),('score21.bin',159667200)]
                 if not (data/name).is_file())
    expect(shutil.disk_usage(work).free>=plan['scratch_bytes']+derive,'insufficient scratch space')
    expect(opts.reserve_mib>=128 and opts.wait_memory>=0, 'invalid device reserve or timeout')
    def device_ready():
        deadline=time.monotonic()+opts.wait_memory
        while True:
            smi=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.free',
                                         '--format=csv,noheader,nounits'],text=True)
            expect(len(smi.splitlines())==1,'run on a single-GPU machine')
            free=int(smi.strip().split(',')[-1])
            if (free-opts.reserve_mib)*(1<<20)>=plan['gpu_bytes']:
                progress(smi.strip())
                return
            left=deadline-time.monotonic()
            expect(left>0,'insufficient free device memory including reserve')
            time.sleep(min(left,5))
    device_ready()
    tools=opts.bin.resolve() if opts.bin else work/'bin'
    if not opts.bin:
        tools.mkdir()
        def compile_one(name):
            cuda=name.endswith('_cuda')
            source={'finish31_cuda':'finish31_cuda.cu', 'mixed31_cuda':'mixed31.cu'}.get(name, name+'.cpp')
            flags=['nvcc','-arch='+opts.arch] if cuda else ['c++','-march=native','-fopenmp']
            run('build-'+name, flags+['-O3','-std=c++17',U/source,'-o',tools/name])
        with ThreadPoolExecutor(max_workers=min(opts.threads,4)) as pool:
            list(pool.map(compile_one, ['finish31','finish31_cuda','mixed31','mixed31_cuda']))
        run('rust',['cargo','build','--release','--locked','--manifest-path',U/'Cargo.toml',
                    '--target-dir',work/'target','-j',str(opts.threads),'--bin','anchors','--bin','uniform'])
        for name in ('anchors','uniform'):
            (tools/name).symlink_to(work/'target/release'/name)

    hashes={name:h for h,name in (x.split() for x in (LOGS/'finish31-inputs.sha256').read_text().splitlines())}
    for name in hashes:
        p = data/name
        if name=='words.bin':
            p = opts.words.resolve() if opts.words else (p if p.exists() else data/'trace16/words.bin')
        if p.exists():
            (work/name).symlink_to(p)
    if not (work/'short.bin').exists() or not (work/'score21.bin').exists():
        # These are derived tables. Their hashes must still match before use.
        for name,src,argv in [('short.bin','short_rank',['526334','short.bin']),
                             ('score21.bin','score21',['relative.bin','anchors.bin',COUNTS,'words.bin','score21.bin'])]:
            if (work/name).exists():
                continue
            if src=='short_rank':
                (work/'cover.bin').symlink_to(data/'cover.bin')
            run('compile-'+src,['nvcc','-arch='+opts.arch,'-std=c++17','-O3',U/(src+'.cu'),'-o',work/src])
            run('derive-'+src,[work/src,*argv])
    def check_input(name):
        expect(digest(work/name)==hashes[name], 'input mismatch '+name)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check_input,hashes))
    print('verified',len(hashes),'inputs',flush=True)
    (work/'ten29.tsv').write_bytes(gzip.decompress((U/'results/repair/ten29.tsv.gz').read_bytes()))
    f = [tools/'finish31','words.bin',COUNTS,'score21.bin']
    panel = [str(opts.stride),'8','0','0','27']
    if opts.profile!='scores':
        run('pilot',f+['pilot',table,*panel],opts.threads)
        files=sorted(table.glob('*.pilot'))
        expect(len(files)==39,'incomplete pilot')
        device_ready()
        run('pilot-read',[tools/'finish31_cuda',*files])
    if opts.reference:
        for name in ['input.m31','input.m31.bits','late.txt','mixed31-reference.log',
                     'mixed31-replay.log','mixed31-late.tsv']:
            shutil.copyfile(opts.reference/name, work/name)
    else:
        run('mixed31-export',[tools/'uniform','--mixed31','ranks.bin','short.bin','ten29.tsv','input.m31'])
        run('mixed31-reference',[tools/'mixed31','words.bin','input.m31','input.m31.bits'],opts.threads)
    def physical():
        t=time.monotonic()
        if not opts.reference:
            run('mixed31-replay',[tools/'anchors','--probe31','words.bin','--mixed31','input.m31'],
                opts.threads//2,'late.txt')
            run('mixed31-late',[tools/'anchors','--probe31','words.bin','--all-file','late.txt','31','10','256','flex'],
                opts.threads//2,'mixed31-late.tsv')
        run('mixed31-check',[sys.executable,'-B',U/'mixed31_check.py','--folder',work,'--inputs','input.m31',
                             '--bits','input.m31.bits','--starts','late.txt','--lean','Mixed31.lean'])
        expect((work/'Mixed31.lean').read_bytes()==(U.parent/'lean/Fto/Mixed31.lean').read_bytes(),
               'Lean certificate mismatch')
        return None if opts.reference else time.monotonic()-t
    def stripe(job):
        b,lo,hi=map(str,job)
        replay_threads = opts.threads//2 if not opts.reference else min(2, opts.threads//2)
        threads=max(1, (opts.threads-replay_threads)//2)
        reuse = opts.reuse_nine and b=='22'
        if reuse:
            for s in range(int(lo),int(hi)):
                name=f'{b}-{s}-g{opts.stride}.f31'
                path=(opts.reuse_nine/'table'/name).resolve(strict=True)
                (table/name).symlink_to(path)
        for stage in (['verify'] if reuse else ['build','verify']):
            run('-'.join((stage,b,lo)), f+[stage,table,str(opts.stride),'0',b,lo,hi],threads)
    jobs={'scores':[],'partial':PARTIAL,'nine':NINE,'full':FULL}[opts.profile]
    if opts.reference:
        physical()
    with ThreadPoolExecutor(max_workers=3) as tasks:
        replay=None if opts.reference else tasks.submit(physical)
        setup=time.monotonic()
        with ThreadPoolExecutor(max_workers=2) as builders:
            list(builders.map(stripe,jobs))
        prepare=time.monotonic()-setup
        expect(len(list(table.glob('*.f31')))==plan['stripes'],'incomplete panel build')
        device_ready()
        run('gpu',[tools/'mixed31_cuda','words.bin','input.m31','input.m31.bits',table,
                   str(opts.stride),str(opts.trials),opts.profile])
        wall=replay.result() if replay else None
    gpu=(work/'gpu.log').read_text()
    result=analyse(gpu,prepare)
    result['first']=analyse(gpu,prepare,'first ')
    result['sparse']=analyse(gpu,prepare,'sparse ')
    expect(result['sparse']['cache_queries']==result['first']['cache_queries'], 'cache use mismatch')
    for mode in (result, result['first'], result['sparse']):
        expect(('cached_seconds' in mode)==bool(jobs), 'missing timing')
    if opts.profile=='full':
        expect(result['cache_queries']==100856640 and result['first']['cache_queries']==27046203,
               'incomplete cache coverage')
    if opts.profile=='nine':
        expect(result['cache_queries']==47607360 and result['first']['cache_queries']==26656097,
               'incomplete coverage of the nine-turn entrances')
    candidates = {'forward': result['first'], 'inverse': result['sparse']}
    best = lambda k: min(candidates, key=lambda name: candidates[name][k])
    direct = best('score_seconds')
    result['preferred_direct'] = direct
    if jobs:
        cached = best('cached_seconds')
        saving = candidates[direct]['score_seconds']-candidates[cached]['cached_seconds']
        setup = result['prepare_seconds']+result['load_seconds']
        result.update(preferred_resident=cached, reused_nine=bool(opts.reuse_nine),
                      best_saving_seconds=saving,
                      batches_to_recover_best=math.ceil(setup/saving) if saving>0 else None)
    result.update(profile=opts.profile,physical_seconds=wall,reused_reference=bool(opts.reference),
                  total_seconds=time.monotonic()-start)
    (work/'passed.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':
    main()
