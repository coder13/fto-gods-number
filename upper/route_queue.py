"""Find and independently replay all gathers. Run beside phase1.bin on Linux.

Use --plans uniform-runs for the workstation layout or --plans . for the
flat CUDA host layout. File pairs ending in .routes and .verified can be
retained. Each .verified receipt records both the plan and route hashes.
"""
import os
import re
import shutil
import subprocess as sp
import time
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

MAP = '753b548ff5f22ddc67cb84502f3359235cf023ad17fb569e62e38cbf34ad55bb'
SAMPLES = {'r0':'b4fc87a125c1973459177404afe100c858fd0614180c37859c7e8fc175999fc0',
           'a0-2':'61de8c5342eaf78ba1de62c322f224f2bdcfbb627ef306dd39ab564a8e79d1dd'}


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def memory():
    line, = [s for s in Path('/proc/meminfo').read_text().splitlines()
             if s.startswith('MemAvailable:')]
    return int(line.split()[1])//1024


def names(until):
    i = 0
    while i < until:
        j = {0:2,26:33}.get(i,min(i+8,766))
        assert j <= until
        yield from (f'r{k}' for k in range(i,j))
        yield f'a{i}-{j}'
        i = j


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--plans',type=Path,required=True)
    p.add_argument('--bin',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--until',type=int,required=True)
    p.add_argument('--after',type=Path,help='wait for a verified depth-12 orbit log')
    p.add_argument('--pause',type=Path,help='stop creating batches while this file exists')
    p.add_argument('--threads',type=int,default=6)
    p.add_argument('--batch',type=int,default=4)
    p.add_argument('--idle',type=int,default=21600)
    p.add_argument('--min-memory',type=int,default=2304,help='available MiB, Linux only')
    a=p.parse_args()
    assert __debug__ and 0<a.until<=766 and min(a.batch,a.threads,a.idle)>0
    assert digest(Path('route-map.bin')) == MAP
    a.out.mkdir(parents=True,exist_ok=True)
    tasks = list(names(a.until))
    assert len(set(tasks)) == len(tasks)
    def plan(k): return a.plans/(k+'.plans')
    def words(k): return a.out/(k+'.routes')
    def stamp(k): return a.out/(k+'.verified')
    def ok(k):
        if not stamp(k).exists():
            return False
        line = stamp(k).read_text().split()
        assert line[:3]==[k,digest(plan(k)),digest(words(k))]
        assert int(line[4])*5==words(k).stat().st_size
        return True
    remaining = [k for k in tasks if not ok(k)]
    while remaining:
        start = time.monotonic()
        group = remaining[:a.batch]
        def ready():
            if a.after and (not a.after.is_file() or
                            'verified depth 12\n' not in a.after.read_text()):
                return False
            if a.pause and a.pause.exists():
                return False
            if a.min_memory and memory() < a.min_memory:
                return False
            return all(plan(k).is_file() and (not k.startswith('a') or
                       plan(k).with_suffix('.fast').is_file()) for k in group)
        while not ready():
            if time.monotonic()-start > a.idle:
                raise TimeoutError('waiting for resources or input '+str(group))
            time.sleep(10)
        assert shutil.disk_usage(a.out).free > 6*2**30
        before = [digest(plan(k)) for k in group]
        # An interrupted generation leaves only private temporary files.
        work = [a.out/(k+'.'+str(os.getpid())+'.tmp') for k in group]
        pairs = [f for k,temp in zip(group,work) for f in (plan(k),temp)]
        t = time.monotonic()
        sp.run([a.bin.resolve()/'find-routes',str(a.threads),*pairs],check=True,
               env=dict(os.environ,RAYON_NUM_THREADS='1'),stdout=os.sys.stderr)
        lines = sp.check_output([a.bin.resolve()/'route-audit',*pairs],text=True).splitlines()
        assert len(lines)==len(group)
        for k,tmp,old,line in zip(group,work,before,lines):
            m = re.fullmatch(re.escape(str(plan(k)))+r' slots (\d+) routes (\d+)',line)
            assert m and digest(plan(k))==old
            assert int(m[2])*5==tmp.stat().st_size
            h = digest(tmp)
            if k in SAMPLES:
                assert h==SAMPLES[k]
            if words(k).exists():
                assert digest(words(k))==h
            tmp.replace(words(k))
            row = f'{k} {old} {h} {m[1]} {m[2]}'
            temp = stamp(k).with_suffix('.pending')
            temp.write_text(row+'\n')
            temp.replace(stamp(k))
            print(row,flush=True)
        remaining = remaining[len(group):]
        print('left',len(remaining),'elapsed',round(time.monotonic()-t,2),flush=True)
    assert all(ok(k) for k in tasks)
    manifest = ''.join(stamp(k).read_text() for k in tasks)
    (a.out/'manifest.txt').write_text(manifest)
    print('complete',len(tasks),'manifest',sha256(manifest.encode()).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
