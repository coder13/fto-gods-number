"""Repeat the favourable pilot, then test depth-ten slots sampled by index."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import unpack
import random
import re
import subprocess

parser = ArgumentParser(description=__doc__)
parser.add_argument('exe')
parser.add_argument('--size', type=int, default=128)
parser.add_argument('--seed', type=int, default=20261230)
parser.add_argument('--db', default='open-orbit9-repeat-away-counts15-96.bin')
args = parser.parse_args()
n = 25085166
pilot = [88630, 119672, 147148, 226340, 294192]
order = random.Random(args.seed).sample(range(n), args.size)
with open('mask0.bin','rb') as f:
    assert f.seek(0,2) == 5*n
    slots = []
    for j in order:
        f.seek(j*5)
        slots.append(unpack('<I',f.read(4))[0])
assert len(set(slots)) == len(slots)
print('sample seed', args.seed, 'slots', len(slots), 'database', args.db, flush=True)
with subprocess.Popen([args.exe, '--db', args.db, *map(str,pilot+slots)],
                      stdout=subprocess.PIPE, text=True) as p:
    first = p.stdout.readline()
    assert ' setup ' in first
    print(first.split(' setup ')[0],flush=True)
    hist, lengths = Counter(), Counter()
    for i,slot in enumerate(pilot+slots):
        line = p.stdout.readline().strip()
        assert line.startswith(f'slot {slot} distinct short D '), line
        d = int(line.split()[-1])
        line = p.stdout.readline().strip()
        assert line.startswith(f'slot {slot} '), line
        k = 0
        if d:
            m = re.search(r'remaining (\d+) histogram from route two \[(.*)\]',line)
            assert m, line
            rem = int(m[1])
            hits = list(map(int, m[2].split(', '))) if m[2] else []
            assert len(hits) == min(d,20)-1
            assert not hits or (hits == sorted(hits,reverse=True) and hits[-1] == rem)
            if rem == 0:
                k = hits.index(0)+2
        else:
            assert 'no short route' in line
            rem = -1
        if i < len(pilot):
            print('pilot', slot, d, k, rem, flush=True)
        else:
            print('sample',slot,d,k,rem,flush=True)
            hist['empty' if k else ('unresolved' if d else 'no short route')] += 1
            lengths[k] += 1
    assert not p.stdout.read()
    assert p.wait() == 0
print('sample outcomes',sorted(hist.items()))
print('first zero, 0 unresolved', sorted(lengths.items()))
print('database sha256',sha256(Path(args.db).read_bytes()).hexdigest())
