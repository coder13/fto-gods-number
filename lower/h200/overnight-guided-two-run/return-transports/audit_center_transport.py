"""Independent physical center-only audit of the frozen transport census."""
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
source = dict(zip(S[0], named[0]))
free = set(S[1])
colors = Counter({36: 3, 37: 3, 38: 3, 41: 3})
same_side = set()
for pal in named:
    lookup = dict(zip(S[0], pal))
    for p, c in group_actions():
        if all(p[j] in lookup for j in S[0]):
            same_side.add(bytes(c[lookup[p[j]]] for j in S[0]))
for m in moves:
    assert bytes(source[m[j]] for j in S[0]) not in same_side
actions = []
for p, c in group_actions():
    if p[S[1][0]] not in S[0]:
        continue
    hp, hc = inv(p), inv(c)
    for m in moves:
        pos = [m[hp[j]] for j in range(60)]
        assert {pos[j] for j in S[0]} == free
        assert {pos[j] for j in S[1]} == set(S[0])
        actions.append((pos, hc, c))
assert len(actions) == 4608

physical_kernels = []
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    cost, _, raw = line.split()
    if int(cost) in (0, 4, 5):
        physical_kernels.append((int(cost), bytes.fromhex(raw)))
native = json.loads((root/"center-transport.json").read_text())["targets"]
rows = []
for s, pal in enumerate(named):
    initial = set()
    for pos, hc, c in actions:
        # Invert the color relabeling to check a legal source free coloring.
        q = bytes(c[v] for v in pal)
        assert Counter(q) == colors
        initial.add(bytes(hc[source[pos[j]]] for j in S[1]))
    assert len(initial) == 4608
    fixed = dict(zip(S[0], pal))
    by_cost = {0: [], 4: [], 5: []}
    free_ix = {j: i for i, j in enumerate(S[1])}
    for cost, p in physical_kernels:
        if all(p[j] in fixed and fixed[p[j]] == fixed[j] for j in S[0]):
            by_cost[cost].append(tuple(free_ix[p[j]] for j in S[1]))
    assert [len(by_cost[c]) for c in (0, 4, 5)] == [1, 48, 48]
    hits = Counter()
    supports = {}
    for cost in (0, 4, 5):
        current = set()
        for p in by_cost[cost]:
            for r in initial:
                out = bytes(r[i] for i in p)
                hits[out] += 1
                current.add(out)
        supports[str(cost)] = len(current)
    hist = Counter(hits.values())
    hist[0] = 369600 - len(hits)
    assert [hist[i] for i in range(98)] == native[s]["multiplicity_hist"]
    rows.append(dict(slice=s, reachable=len(hits), missing=hist[0], support_by_cost=supports))
out = dict(scope="Physical center-only replay of the one-move and 0/4/5-kernel projection. "
           "Source named palette 0, all free centers, edges and corners unrestricted.",
           targets=rows, seconds=time.monotonic()-t)
(root/"center-transport-audit.json").write_text(json.dumps(out, indent=2)+"\n")
print("checked", len(rows), "targets in", out["seconds"], flush=True)
