"""Physically replay the center projection for the two proposed source slices."""
from itertools import combinations
from collections import Counter, defaultdict
from pathlib import Path
import json, os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, identity, moves, step, play, group_actions
from global_checker_guard_slice_seeds import S, inv, transform

t0 = time.monotonic()
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
prefix = "center-repair-no-kernel" if "--no-kernel" in sys.argv else "center-repair"
report = json.loads((root/(prefix+".json")).read_text())
max_kernel_cost = report.get("max_kernel_cost", 5)
targets = json.loads((root/"center-source-cover.json").read_text())["targets"]
colors0, colors1 = (39, 40, 42, 43), (36, 37, 38, 41)
codes = []
for a in combinations(range(12), 3):
    rest = tuple(i for i in range(12) if i not in a)
    for b in combinations(rest, 3):
        rem = tuple(i for i in rest if i not in b)
        for c in combinations(rem, 3):
            codes.append(sum(1 << (2*i) for i in b) + sum(2 << (2*i) for i in c)
                         + sum(3 << (2*i) for i in rem if i not in c))
codes.sort()
def decode(rank, colors):
    return bytes(colors[(codes[rank] >> (2*i)) & 3] for i in range(12))
def inverse_perm(p):
    return tuple(p.index(i) for i in range(len(p)))

group = group_actions()
sources = [(r["source_rank"], decode(r["source_rank"], colors0)) for r in report["greedy"]]
assert len(sources) == 2 and sources[0][1] != sources[1][1]
for _, src in sources:
    assert src not in named
    for p, c in group:
        if all(p[j] in S[0] for j in S[0]):
            look = dict(zip(S[0], src))
            assert bytes(c[look[p[j]]] for j in S[0]) not in named
for p, c in group:
    if all(p[j] in S[0] for j in S[0]):
        look = dict(zip(S[0], sources[0][1]))
        assert bytes(c[look[p[j]]] for j in S[0]) != sources[1][1]

kernels = [[] for _ in named]
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    cost, word, raw = line.split()
    cost = int(cost)
    if cost not in (0, 4, 5) or cost > max_kernel_cost:
        continue
    w = [] if word == "-" else [int(c, 16) for c in word]
    p = bytes.fromhex(raw)
    assert len(w) == cost and play(identity, w) == p
    for s, pal in enumerate(named):
        fixed = dict(zip(S[0], pal))
        if all(p[j] in fixed and fixed[p[j]] == fixed[j] for j in S[0]):
            perm = tuple(S[1].index(p[j]) for j in S[1])
            kernels[s].append((cost, w, inverse_perm(perm)))

# Index the desired final palettes by their preimages under each physical kernel.
wanted = {}
for s, row in enumerate(targets):
    for r in row["unowned_ranks"]:
        final = decode(r, colors1)
        for cost, w, ip in kernels[s]:
            before = bytes(final[i] for i in ip)
            wanted.setdefault(before, []).append((s, r, cost, w))
all_holes = {(s, r) for s, row in enumerate(targets) for r in row["unowned_ranks"]}
found = {}
for source_rank, src in sources:
    fixed = dict(zip(S[0], src))
    for gi, (p, c) in enumerate(group):
        hp, hc = inv(p), inv(c)
        for mi, move in enumerate(moves):
            pos = [move[hp[j]] for j in range(60)]
            if set(pos[j] for j in S[1]) == set(S[0]):
                before = bytes(hc[fixed[pos[j]]] for j in S[1])
                candidates = wanted.get(before, ())
            else:
                assert set(pos[j] for j in S[0]) == set(S[0])
                after = bytes(hc[fixed[pos[j]]] for j in S[0])
                candidates = [(s, r, 0, []) for s, row in enumerate(targets)
                              if after == named[s] for r in row["unowned_ranks"]]
            for s, r, cost, word in candidates:
                key = (s, r)
                if key in found and found[key]["tail_cost"] <= 1 + cost:
                    continue
                # Construct a legal balanced source coloring and replay the
                # actual move, normalization and kernel on all 24 center sites.
                target0, target1 = named[s], decode(r, colors1)
                if set(pos[j] for j in S[1]) == set(S[0]):
                    # Recover the opposite source side from the normalized target.
                    normalized = dict(zip(S[0], target0))
                    x = bytearray(solved)
                    for j, v in fixed.items(): x[j] = v
                    for j in S[0]: x[pos[j]] = c[normalized[j]]
                else:
                    x = bytearray(solved)
                    for j, v in fixed.items(): x[j] = v
                    for j, v in zip(S[1], target1): x[pos[j]] = c[v]
                assert Counter(x[j] for j in S[1]) == Counter({v: 3 for v in colors1})
                y = transform(step(bytes(x), move), hp, hc)
                z = play(y, word)
                assert bytes(z[j] for j in S[0]) == target0
                assert bytes(z[j] for j in S[1]) == target1
                found[key] = dict(slice=s, palette_rank=r, source_rank=source_rank,
                                  move=mi, symmetry=gi, kernel=word, tail_cost=1+cost,
                                  source_opposite=bytes(x[j] for j in S[1]).hex())
assert set(found) == all_holes
rows = [found[k] for k in sorted(found)]
out = dict(scope="Physical center-only replay. Source slices are assumed available at "
                 "the remaining move budget; edges and corners are unrestricted.",
           source_ranks=[r for r, _ in sources], source_palettes=[p.hex() for _, p in sources],
           checked=len(rows), tail_cost_hist=dict(sorted(Counter(r["tail_cost"] for r in rows).items())),
           seconds=time.monotonic()-t0)
(root/(prefix+"-audit.json")).write_text(json.dumps(out, indent=2)+"\n")
with (root/(prefix+"-witnesses.tsv")).open("w") as f:
    for r in rows:
        f.write("\t".join(map(str, (r["slice"], r["palette_rank"], r["source_rank"],
            r["move"], r["symmetry"], "".join(format(m, "x") for m in r["kernel"]) or "-",
            r["tail_cost"], r["source_opposite"])))+"\n")
print(json.dumps(out), flush=True)
