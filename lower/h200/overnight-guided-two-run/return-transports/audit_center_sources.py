"""Independently replay the missing-center claim using physical permutations."""
from itertools import combinations
from collections import Counter
from pathlib import Path
import json, os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, group_actions
from global_checker_guard_slice_seeds import S, inv

t = time.monotonic()
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
colors = (36, 37, 38, 41)
digit = {c: i for i, c in enumerate(colors)}
group = group_actions()
initial = set()
same = set()
named_index = {p: i for i, p in enumerate(named)}
for p, c in group:
    swap = p[S[1][0]] in S[0]
    hp, hc = inv(p), inv(c)
    for m in moves:
        pos = tuple(m[hp[j]] for j in range(60))
        if swap:
            assert {pos[j] for j in S[0]} == set(S[1])
            assert {pos[j] for j in S[1]} == set(S[0])
            for pal in named:
                assert Counter(c[v] for v in pal) == Counter({v: 3 for v in colors})
                src = dict(zip(S[0], pal))
                initial.add(bytes(hc[src[pos[j]]] for j in S[1]))
        else:
            for t0, pal in enumerate(named):
                src = dict(zip(S[0], pal))
                out = bytes(hc[src[pos[j]]] for j in S[0])
                if out in named_index:
                    same.add((t0, named_index[out]))

# Generate balanced colorings in numeric-code order without using the native
# rank table or its kernel export.
codes = []
for a in combinations(range(12), 3):
    rest = tuple(i for i in range(12) if i not in a)
    for b in combinations(rest, 3):
        rem = tuple(i for i in rest if i not in b)
        for c in combinations(rem, 3):
            codes.append(sum(1 << (2*i) for i in b) + sum(2 << (2*i) for i in c)
                         + sum(3 << (2*i) for i in rem if i not in c))
codes.sort()
def decode(code):
    return bytes(colors[(code >> (2*i)) & 3] for i in range(12))
def parity(p):
    return sum(a > b for i, a in enumerate(p) for b in p[i+1:]) % 2
def pattern(code):
    x = [(code >> (2*i)) & 3 for i in range(12)]
    rows = [x[i:i+3] for i in range(0, 12, 3)]
    if any(len(set(r)) != 3 for r in rows):
        return False
    m = [r + [next(iter(set(range(4))-set(r)))] for r in rows]
    k = m[0][0]
    a = [m[i][0] ^ k for i in range(4)]
    b = [m[0][j] ^ k for j in range(4)]
    if len(set(a)) != 4 or len(set(b)) != 4:
        return False
    return (all(m[i][j] == k ^ a[i] ^ b[j] for i in range(4) for j in range(4))
            and parity(a) != parity(b) and b != [a[j] for j in (0, 1, 3, 2)])

native = json.loads((root/"center-source-cover.json").read_text())["targets"]
pattern_ranks = {i for i, c in enumerate(codes) if pattern(c)}
assert len(pattern_ranks) == 48
physical = []
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    cost, _, raw = line.split()
    if int(cost) in (0, 4, 5):
        physical.append(bytes.fromhex(raw))
free_ix = {j: i for i, j in enumerate(S[1])}
checked_holes = 0
for s, pal in enumerate(named):
    holes = set(native[s]["unowned_ranks"])
    if any(tgt == s for _, tgt in same):
        assert not holes
        continue
    assert holes == pattern_ranks
    fixed = dict(zip(S[0], pal))
    inverse_kernels = []
    for p in physical:
        if not all(p[j] in fixed and fixed[p[j]] == fixed[j] for j in S[0]):
            continue
        perm = tuple(free_ix[p[j]] for j in S[1])
        inverse_kernels.append(tuple(perm.index(i) for i in range(12)))
    assert len(inverse_kernels) == 97
    for r in holes:
        x = decode(codes[r])
        assert all(bytes(x[i] for i in p) not in initial for p in inverse_kernels)
        checked_holes += 1
    # A complete forward enumeration independently checks one target's union.
    if s == 0:
        reached = set()
        for ip in inverse_kernels:
            p = tuple(ip.index(i) for i in range(12))
            reached.update(bytes(x[i] for i in p) for x in initial)
        assert {i for i, c in enumerate(codes) if decode(c) not in reached} == holes
out = dict(scope="Physical center-only inverse checks of all reported holes; "
                 "one full independent forward union; coordinate predicate checked on all balanced palettes.",
           initial_palettes=len(initial), same_side_pairs=sorted(same),
           checked_holes=checked_holes, pattern_count=len(pattern_ranks),
           full_forward_targets=[0], seconds=time.monotonic()-t)
(root/"center-source-audit.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
