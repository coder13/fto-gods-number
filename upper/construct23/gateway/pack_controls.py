"""Pack deterministic nonidentity native route controls for Lean.

Usage: python3 pack_controls.py NATIVE_DIRECTORY > ../GatewayPackedControl.lean
The full route tables remain native evidence. Only the first two nonidentity
records of each table are emitted by this script.
"""
import sys
from pathlib import Path

base = Path(sys.argv[1])
sites = [36,37,38,39,40,41,42,43,44,51,52,53]
model = [bytes.fromhex(s) for s in (base / 'model.txt').read_text().splitlines()]

def labels(pattern):
    blocks = [[int(c,16) for c in block] for block in pattern.split('.')]
    assert sorted(sum(blocks, [])) == list(range(12))
    assert all(len(b) == 3 for b in blocks)
    return [next(min(b) for b in blocks if i in b) for i in range(12)]

def pack(a):
    return sum(x << (4*i) for i,x in enumerate(a))

def record(line):
    u,w,v,_ = line.split()
    if w == '-':
        w = ''
    a,b = labels(u), labels(v)
    pull = sites[:]
    # A word acts on states by pullback, with the last move read first.
    for m in reversed(w):
        pull = [model[int(m,16)][j] for j in pull]
    after = [a[sites.index(j)] for j in pull]
    rename = {}
    for x,y in zip(b,after):
        assert x not in rename or rename[x] == y
        rename[x] = y
    assert len(set(rename.values())) == len(rename)
    missing = sorted(set(range(12)) - set(rename.values()))
    for x in sorted(set(range(12)) - set(rename)):
        rename[x] = missing.pop(0)
    return pack(a), [int(c,16) for c in w], pack(b), pack([rename[i] for i in range(12)]),u,v

print('import GatewayPacked')
print('namespace Fto.Construct23.GatewayPackedControl')
print('open Fto Fto.Construct23.GatewayPacked Fto.Construct23.GatewayKey')
print('set_option maxHeartbeats 30000000')
n = 0
for radius in (1,2):
    found = 0
    for line in (base / f'route{radius}.tsv').read_text().splitlines():
        if line.split()[1] == '-':
            continue
        u,w,v,r,src,dst = record(line)
        print(f'-- route{radius}: {src} -> {dst}')
        print(f'def rename{n} : Fin 12 → Fin 12 := label {r}')
        print(f'theorem check{n} : check {u} {w} {v} rename{n} = true := by decide +kernel')
        print(f'theorem endpoint{n} : key (run (rep {u}) {w}) = key (rep {v}) :=')
        print(f'  endpoint _ _ _ _ check{n}')
        n += 1
        found += 1
        if found == 2:
            break
assert n == 4
print('#print axioms endpoint0')
print('end Fto.Construct23.GatewayPackedControl')
