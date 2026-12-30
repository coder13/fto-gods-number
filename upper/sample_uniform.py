"""Independently recompute selected CUDA counts in the scalar Rust solver.

From data/upper after completing a block range. A hash of the block ID
selects two zero rows, including a shortest such plan, and a positive
control. Also test a largest survivor count and every missing route.
The original CUDA output is used to select cases and compare answers
only. The Rust solver reconstructs its own turns and corner conjugates.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import os
import re
import subprocess as sp
import time

from uniform_blocks import BIN, DB, path, block


def choose(i,flat):
    src = path(i,'fast')
    if flat:
        src = Path(src.name)
    rows = [tuple(map(int,line.split())) for line in src.read_bytes().splitlines()]
    assert [r[0] for r in rows] == block(i)
    zero = [r for r in rows if r[2] == 0]
    positive = [r for r in rows if r[2] > 0]
    picked = [r for r in rows if r[2] < 0]
    def pick(data,label):
        seed = sha256(f'fto-32/{i}/{label}'.encode()).digest()
        entry = data[int.from_bytes(seed[:8],'little') % len(data)]
        if entry not in picked:
            picked.append(entry)
    if zero:
        few = min(r[1] for r in zero)
        pick([r for r in zero if r[1] == few],'short')
        if len(zero) > 1:
            pick([r for r in zero if r not in picked],'zero')
    if positive:
        pick(positive,'positive')
        high = max(r[2] for r in positive)
        pick([r for r in positive if r[2] == high],'high')
    assert picked
    return sorted(picked)


def audit(first,until,flat):
    entries = [(i,*r) for i in range(first,until) for r in choose(i,flat)]
    name = Path(f'sample-{first}-{until}')
    slots = name.with_suffix('.slots')
    slots.write_text(''.join(f'{slot}\n' for _,slot,_,_ in entries))
    assert len(entries) == len(set(slots.read_text().split()))
    log = name.with_suffix('.rust')
    with log.open('w') as out:
        sp.run([BIN,'--db',DB,'--slots',slots],check=True,stdout=out,
               env=dict(os.environ,RAYON_NUM_THREADS='1'))
    source = iter(log.read_text().splitlines())
    assert next(source).startswith('short union 78975 inverse corners 11520 setup ')
    for i,slot,n,count in entries:
        row = next(source)
        m = re.fullmatch(fr'slot {slot} distinct short D (\d+)',row)
        assert m and min(20,int(m[1])) == n, row
        result = next(source)
        if n:
            match = re.fullmatch(fr'slot {slot} sieve \S+ remaining (\d+) histogram from route two (\[.*\])',result)
            assert match and int(match[1]) == count,(i,slot,n,count,result)
        else:
            assert result == f'slot {slot} unresolved (no short route)' and count == -1
    assert next(source,None) is None
    serial = ''.join(f'{i} {slot} {n} {count}\n' for i,slot,n,count in entries).encode()
    name.with_suffix('.verified').write_bytes(serial)
    print(first,until,'matched',len(entries),'zeros',sum(r[-1]==0 for r in entries),
          'positive',sum(r[-1]>0 for r in entries),'missing',sum(r[-1]<0 for r in entries),
          'sha256',sha256(serial).hexdigest(),flush=True)


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--first',required=True,type=int)
    p.add_argument('--until',required=True,type=int)
    p.add_argument('--batch',default=32,type=int)
    p.add_argument('--flat',action='store_true',help='GPU worker layout with r*.fast in cwd')
    p.add_argument('--wait',type=int,default=0,help='seconds to wait for each atomic batch')
    p.add_argument('--after',type=Path,help='wait for this file before starting')
    a=p.parse_args()
    assert __debug__ and 0 <= a.first < a.until <= 766 and a.batch > 0
    for i in range(a.first,a.until,a.batch):
        stop = min(i+a.batch,a.until)
        start = time.monotonic()
        def ready(j):
            f = path(j,'fast')
            return (Path(f.name) if a.flat else f).is_file()
        while (a.after and not a.after.is_file()) or not all(map(ready,range(i,stop))):
            if time.monotonic()-start >= a.wait:
                raise TimeoutError('missing input before '+str(stop))
            time.sleep(15)
        audit(i,stop,a.flat)
