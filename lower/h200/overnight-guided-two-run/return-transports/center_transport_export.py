"""Export the frozen destination-local kernels for a center-only census."""
from itertools import combinations
from pathlib import Path
import json, os, struct, sys

root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from global_checker_guard_slice_seeds import S

plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
assert len(named) == 24
codes = []
for a in combinations(range(12), 3):
    rest = tuple(i for i in range(12) if i not in a)
    for b in combinations(rest, 3):
        rem = tuple(i for i in rest if i not in b)
        for c in combinations(rem, 3):
            codes.append(sum(1 << (2*i) for i in b) + sum(2 << (2*i) for i in c)
                         + sum(3 << (2*i) for i in rem if i not in c))
assert len(set(codes)) == 369600
with (root/"center-codes.bin").open("wb") as f:
    for code in sorted(codes):
        f.write(struct.pack("<I", code))
free = {v: i for i, v in enumerate(S[1])}
kernels = [[] for _ in named]
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    cost, _, raw = line.split()
    cost = int(cost)
    if cost not in (0, 4, 5):
        continue
    p = bytes.fromhex(raw)
    assert p[24:36] == bytes(range(24, 36))
    for s, pal in enumerate(named):
        fixed = dict(zip(S[0], pal))
        if not all(p[j] in fixed and fixed[p[j]] == fixed[j] for j in fixed):
            continue
        kernels[s].append((cost, bytes(free[p[j]] for j in S[1])))
assert all(sorted(c for c, p in row).count(c) == n
           for row in kernels for c, n in ((0, 1), (4, 48), (5, 48)))
with (root/"center-kernels.bin").open("wb") as f:
    for s, row in enumerate(kernels):
        for cost, perm in row:
            f.write(bytes((s, cost)) + perm)
print("exported", len(codes), "center codes and", sum(map(len, kernels)), "kernels")
