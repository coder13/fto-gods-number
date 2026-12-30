"""Produce the rank-ten receipts in data/upper. Run concurrently with prepare32.

GPU passes are pipelined with CPU refinements. A restart uses only complete,
hash-checked groups. rank_checkpoint --recheck is still mandatory afterwards.
"""
import argparse
import os
from pathlib import Path
import subprocess as sp
import time
from concurrent.futures import ThreadPoolExecutor
from prepare32 import verify
import uniform_blocks as s
import refine_blocks as r
import all_blocks as a
from rank_checkpoint import batches
from deep_rows import exceptional

EX10, _ = exceptional()
SHORT = 'plans fast pairs refined passed open'.split()
FULL = SHORT + 'starts starts.open finish done left'.split()


def wait_for(f):
    end = time.monotonic()+900
    while not f.is_file():
        if time.monotonic() > end:
            raise TimeoutError(f)
        time.sleep(1)


def refine(i):
    name = lambda suffix: s.path(i,suffix)
    with name('refining').open('w') as out, name('progress').open('w') as err:
        sp.run([s.BIN,'--db',s.DB,'--pairs',name('pairs')],stdout=out,
               stderr=err,check=True,env=dict(os.environ,RAYON_NUM_THREADS='1'))
    name('refining').replace(name('refined'))
    verify(name('refined'))
    s.validate(i)
    r.validate(i,10000)


def short(i):
    src = s.path(i,'plans')
    wait_for(src)
    verify(src)
    s.compute(i,None)
    fast = s.path(i,'fast')
    verify(fast)
    temp = s.path(i,'temp')
    sp.run(['./sieve',src,'capture',fast,'10000',temp],stdout=sp.DEVNULL,check=True)
    temp.replace(s.path(i,'pairs'))
    verify(s.path(i,'pairs'))


def manifest(lo,hi):
    files = [s.path(i,x) for i in range(lo,hi) for x in SHORT]
    files.extend(a.file(f'{lo}-{hi}',x) for x in FULL)
    return ''.join(f'{verify(f)}  {f.name}\n' for f in files)


def finish(lo,hi,futures,start):
    for f in futures:
        f.result()
    key = f'{lo}-{hi}'
    pending,passed = a.inputs(lo,hi)
    # No empty all-shape group has been seen. Never invent a placeholder
    # plan or silently drop a group from the independent route audit.
    if not pending:
        raise ValueError(f'empty all-shape group {key}, review before continuing')
    a.run(key,pending,None,200000)
    a.audit(key,pending,passed,200000)
    left = set(map(int,a.file(key,'left').read_text().split()))
    if left - EX10:
        raise ValueError(f'ordinary residuals in {key}: {sorted(left-EX10)}')
    receipt = manifest(lo,hi)
    tmp = a.file(key,'writing')
    tmp.write_text(receipt)
    tmp.replace(a.file(key,'checked'))
    print('group',key,'complete','deferred',len(left),'elapsed',round(time.monotonic()-start,2),flush=True)


def main(until):
    assert __debug__ and 0 < until <= 766
    os.environ.update(RAYON_NUM_THREADS='1')
    t = time.monotonic()
    groups = list(batches(until))
    completions = []
    with ThreadPoolExecutor(4) as cpu, ThreadPoolExecutor(2) as end:
        for lo,hi in groups:
            mark = a.file(f'{lo}-{hi}','checked')
            if mark.exists():
                assert mark.read_text() == manifest(lo,hi)
                print('rechecked group',lo,hi,flush=True)
                continue
            futures = []
            for i in range(lo,hi):
                for f in completions:
                    if f.done():
                        f.result()
                short(i)
                futures.append(cpu.submit(refine,i))
                print('gpu',i+1,'of',until,'elapsed',round(time.monotonic()-t,2),flush=True)
            job = end.submit(finish,lo,hi,futures,t)
            completions.append(job)
            # Both methods and all secondary cases must match on the pilot.
            if lo == 0:
                job.result()
        for f in completions:
            f.result()
    print('generated',until,'blocks in',round(time.monotonic()-t,2),'seconds. Independent checks required.')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--until',type=int,default=766)
    main(p.parse_args().until)
