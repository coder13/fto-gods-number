"""Dual-replay a deterministic sample of charged destination-kernel routes."""
from pathlib import Path
from itertools import combinations
from random import Random
import json, os, struct, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, moves, frames, step, play, undo, group_actions
from global_checker_guard_slice_seeds import S, transform, inv
from global_checker_route import A, End
from extend23 import check, rename

t = time.monotonic()
plan = json.loads((project / "results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
images = {}
for i, pal in enumerate(named):
    src = dict(zip(S[0], pal))
    for p, c in group_actions():
        if all(p[j] in src for j in S[1]):
            q = bytes(c[src[p[j]]] for j in S[1])
            assert q not in images
            images[q] = (i, inv(p), inv(c))

digit = {c: i for i, c in enumerate((36, 37, 38, 41))}
def code(p):
    return sum(digit[c] << (2*i) for i, c in enumerate(p))
codes = []
for a in combinations(range(12), 3):
    rest = tuple(i for i in range(12) if i not in a)
    for b in combinations(rest, 3):
        rem = tuple(i for i in rest if i not in b)
        for c in combinations(rem, 3):
            codes.append(sum(1 << (2*i) for i in b) + sum(2 << (2*i) for i in c)
                         + sum(3 << (2*i) for i in rem if i not in c))
rank = {v: i for i, v in enumerate(sorted(codes))}
corners = sorted(step(solved, p)[:24] for p in End(A).core)
ci = {c: i for i, c in enumerate(corners)}
raw = (root.parent / "transfer-union/edges.bin").read_bytes()
edges = {raw[i:i+12]: i//12 for i in range(0, len(raw), 12)}

kernels = [[] for _ in named]
for line in (root / "edge-kernel.tsv").read_text().splitlines():
    cost, w, rawperm = line.split()
    cost = int(cost)
    if cost not in (4, 5):
        continue
    w = [int(c, 16) for c in w]
    perm = bytes.fromhex(rawperm)
    for i, pal in enumerate(named):
        lookup = dict(zip(S[0], pal))
        if all(perm[j] in lookup and lookup[perm[j]] == lookup[j] for j in S[0]):
            kernels[i].append((cost, w))

def word(s):
    return [] if s == "-" else [int(c, 16) for c in s]

candidates = []
for line in (root / "cheap8.samples.tsv").read_text().splitlines():
    fr, w, l, r, h, _, cost, _ = line.split()
    fr, cost = int(fr), int(cost)
    if cost > 18:
        continue
    x, u = bytes.fromhex(h), word(w) + word(l) + word(r)
    assert len(u) == cost and play(frames[fr], u) == x
    for m in range(16):
        z = step(x, moves[m])
        route = images.get(bytes(z[j] for j in S[1]))
        if route is None:
            continue
        i, hp, hc = route
        y = transform(z, hp, hc)
        for kcost, kw in kernels[i]:
            if cost + 1 + kcost <= 23:
                candidates.append((cost, x, u, m, i, hp, y, kcost, kw))
assert candidates
rows = []
for cost, x, u, m, i, hp, y, kcost, kw in Random(20270102).sample(candidates, min(64, len(candidates))):
    out = play(y, kw)
    sol = undo(kw) + rename(hp, undo(u + [m]))
    assert len(sol) == cost + 1 + kcost <= 23
    check(out, sol, 23)
    assert bytes(out[j] for j in S[0]) == named[i]
    e = edges[out[24:36]]
    q = rank[code(bytes(out[j] for j in S[1]))]
    key = (((i*len(edges)+e)*369600+q)*11520+ci[out[:24]])
    rows.append(dict(key=key, tier=2 if len(sol) <= 22 else 1, cost=len(sol),
                     state=out.hex(), solution="".join(format(v, "x") for v in sol), slice=i))
with (root / "post-transport8-heldout.bin").open("wb") as f:
    for row in rows:
        f.write(struct.pack("<Q", (row["key"] << 2) | row["tier"]))
(root / "post-transport8-heldout.json").write_text(json.dumps(dict(
    candidates=len(candidates), replayed=len(rows), seconds=time.monotonic()-t, rows=rows), indent=2) + "\n")
print("dual replayed", len(rows), "of", len(candidates), "in", time.monotonic()-t, flush=True)
