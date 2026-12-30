"""Reconcile checked rank-ten slots against the original packed ranks.

Run in data/upper after rank_checkpoint.py. Each complete centre row must
have exactly the expected high slots after adding the Lean exceptions.
Only the rows requested by --trial are exported as kernel test inputs.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import unpack
import re

from plane_rows import PLANE, ROW, transpose
from uniform_blocks import WIDTH, N

COLUMNS = PLANE*8
CENTRES = 1396
LEAN = Path(__file__).resolve().parents[1]/'lean'
LUT = bytes(int((x&15)>=10) + 2*int((x>>4)>=10) for x in range(256))


def exceptional():
    source = (LEAN/'Fto/RareSlots.lean').read_text()
    ids = re.search(r'def rareSlots : List Slot := \[([0-9,\s]+)\]',source)[1]
    ids = [int(x) for x in ids.split(',')]
    raw = [int(line.split()[0]) for f in ['rare/raw','eleven-graph/raw']
           for line in Path(f).read_text().splitlines()]
    assert ids == raw and len(set(ids)) == 18
    return set(ids[:15]),set(ids[15:])


def mark(row, index):
    j,b = divmod(index,8)
    assert not (row[j] >> b) & 1
    row[j] |= 1 << b


def high(raw):
    assert len(raw) == ROW
    return sum(int.from_bytes(raw[i::4].translate(LUT),'little') << (2*i) for i in range(4))


def emit(c, raw, mask):
    root = Path('bitroute')
    root.mkdir(exist_ok=True)
    (root/f'row{c}.bin').write_bytes(transpose(raw))
    (root/f'done{c}.bin').write_bytes(mask)
    print('trial',c,'passed',int.from_bytes(mask,'little').bit_count(),'sha256',sha256(mask).hexdigest())


def compare(args):
    ex10,ex11 = exceptional()
    name = f'checkpoint{args.until-1:03}'
    unresolved = list(map(int,Path(name+'.open').read_text().split()))
    assert len(unresolved) == len(set(unresolved))
    pending = set(unresolved) - ex10
    print('unresolved',len(unresolved),'deferred',sorted(set(unresolved)&ex10),'ordinary',sorted(pending))
    count = min(args.until*WIDTH,N)
    # Blocks follow increasing row order. Use the lowest row of the next
    # block as a conservative exclusive limit. The row check itself tests
    # exact equality on the prefix and does not depend on that order.
    with open('mask0.bin','rb') as source:
        source.seek(count*5)
        limit = CENTRES if count == N else unpack('<IB',source.read(5))[0] // COLUMNS
    assert set(args.trial) <= set(range(limit))
    passed = 0
    verified = 0
    digest = sha256()
    with open(name+'.passed') as src, open('ranks.bin','rb') as ranks:
        it = map(int,src)
        k = next(it,None)
        for c in range(limit):
            raw = ranks.read(ROW)
            bits = bytearray(PLANE)
            while k is not None and k < (c+1)*COLUMNS:
                assert c*COLUMNS <= k and k not in unresolved
                mark(bits,k%COLUMNS)
                k = next(it,None)
                passed += 1
            done = int.from_bytes(bits,'little')
            rare = sum(1 << (i%COLUMNS) for i in ex10|ex11 if i//COLUMNS == c)
            needed = high(raw)
            assert not done & ~needed and not rare & ~needed
            missing = needed & ~(done|rare)
            expected = sum(1 << (i%COLUMNS) for i in pending if i//COLUMNS == c)
            assert missing == expected, (c,missing.bit_count(),expected.bit_count())
            if not missing:
                verified += 1
            digest.update(bits)
            if c in args.trial:
                assert missing == 0
                emit(c,raw,bits)
        extra = int(k is not None) + sum(1 for _ in it)
    assert passed + extra + len(unresolved) == count
    print('complete rows',limit,'matched',verified,'passed in rows',passed,
          'partial row slots',extra,'mask sha256',digest.hexdigest())
    if args.until == 766:
        assert not pending and limit == verified == CENTRES and extra == 0
        print('all ordinary rank-ten slots accounted for under external checks')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--until',required=True,type=int)
    p.add_argument('--trial',nargs='*',type=int,default=[])
    args = p.parse_args()
    assert __debug__ and 0 < args.until <= 766
    compare(args)
