"""Compute witnesses for one rank-row comparison using the 21 physical routes.

Run in data/upper after the generator binaries and ranks.bin are present.
Each move gets a separate file so Lean can check them independently.
"""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re

from plane_rows import ROW, PLANE, transpose

ROOT = Path('bitroute')
DATA = Path(__file__).resolve().parents[1]/'lean/Fto/CentreData.lean'
W = PLANE*8
ALL = (1<<W)-1


def column(name):
    return int(re.search(r'def '+name+r' : Nat := (0x[0-9a-f]+)',DATA.read_text()).group(1),16)


TURNS, WORDS = column('turns'), column('words')


def path(c, m):
    z = (TURNS >> (20*(16*c+m))) & ((1<<20)-1)
    v = (WORDS >> (32*(z>>11))) & 0xffffffff
    steps = []
    while v:
        v, k = divmod(v-1,5)
        steps.append(f'gen{k}')
    assert len(steps) <= 12
    return z%2048, steps + [f'turn{m}']


@lru_cache(6)
def network(name):
    raw = (ROOT/(name+'.bin')).read_bytes()
    width = 524292
    assert len(raw) == 43*width
    return [(int.from_bytes(raw[i:i+4],'little'),
             int.from_bytes(raw[i+4:i+width],'little')) for i in range(0,len(raw),width)]


def route(steps, planes):
    xs = list(planes)
    for name in steps:
        for d, mask in network(name):
            for j,x in enumerate(xs):
                t = (x ^ (x >> d)) & mask
                xs[j] = x ^ t ^ (t<<d)
    assert all(x <= ALL for x in xs)
    return xs


def below(p,q):
    borrow = 0
    for a,b in zip(p,q):
        borrow = (b | borrow) ^ (a & (b ^ borrow))
    return borrow


@lru_cache(20)
def row(c):
    with Path('ranks.bin').open('rb') as f:
        f.seek(ROW*c)
        raw = transpose(f.read(ROW))
    name = ROOT/f'row{c}.bin'
    if not name.exists():
        name.write_bytes(raw)
    else:
        assert name.read_bytes() == raw
    return [int.from_bytes(raw[i:i+PLANE],'little') for i in range(0,ROW,PLANE)]


def check(c,scratch=None):
    text = (DATA.parent/'SeedGraph.lean').read_text().split('def slots : List Slot := [')[1].split(']')[0]
    seeds = sum(1<<(q%W) for q in map(int,text.split(',')) if q//W == c)
    p = row(c)
    high = p[3] & (p[2] | p[1])
    clear = seeds | high
    print('row',c,'bits',W,'seeds',seeds.bit_count(),'high',high.bit_count(),flush=True)
    for m in range(16):
        dest, steps = path(c,m)
        mark = below(route(steps,row(dest)),p)
        raw = mark.to_bytes(PLANE,'little')
        output = ROOT/f'less{c}-{m}.bin' if scratch is None else scratch/f'less-{m}.bin'
        output.write_bytes(raw)
        new = (mark & ~clear).bit_count()
        clear |= mark
        print('move',m,'destination',dest,'steps',len(steps),'lower',mark.bit_count(),
              'new',new,'sha256',sha256(raw).hexdigest(),flush=True)
    print('open',(ALL^clear).bit_count())
    assert clear == ALL


if __name__ == '__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('centre',type=int)
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    assert 0 <= args.centre < 1396
    check(args.centre,args.scratch)
