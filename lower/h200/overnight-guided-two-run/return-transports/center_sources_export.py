"""Project all 24 named source palettes through the frozen side-swapping moves."""
from pathlib import Path
import json, os, struct, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, group_actions
from global_checker_guard_slice_seeds import S, inv

plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {c: i for i, c in enumerate(codes)}
digit = {c: i for i, c in enumerate((36, 37, 38, 41))}
actions = []
preserving = []
for p, c in group_actions():
    if p[S[1][0]] not in S[0]:
        assert {p[j] for j in S[0]} == set(S[0])
        preserving.append((p, c))
        continue
    hp, hc = inv(p), inv(c)
    for m in moves:
        pos = tuple(m[hp[j]] for j in range(60))
        assert {pos[j] for j in S[1]} == set(S[0])
        actions.append((pos, hc))
with (root/"center-sources.bin").open("wb") as f:
    for t, pal in enumerate(named):
        source = dict(zip(S[0], pal))
        reached = []
        for pos, hc in actions:
            code = sum(digit[hc[source[pos[j]]]] << (2*i) for i, j in enumerate(S[1]))
            reached.append(rank[code])
        if t == 0:
            assert len(set(reached)) == 4608
            route_bytes = (root.parent/"transfer-union/routes.bin").read_bytes()
            for s in range(24):
                expected = {r for q, target, e, r, a in struct.iter_unpack("<5I", route_bytes) if target == s}
                assert set(reached) == expected
        print("source", t, "distinct initial palettes", len(set(reached)))
        f.write(struct.pack("<4608I", *reached))
assert len(preserving) == 288
named_index = {p: s for s, p in enumerate(named)}
same = set()
for t, pal in enumerate(named):
    source = dict(zip(S[0], pal))
    for m in moves:
        after = {j: source[m[j]] for j in S[0]}
        for p, c in preserving:
            out = bytes(c[after[p[j]]] for j in S[0])
            if out in named_index:
                same.add((t, named_index[out]))
with (root/"center-same-side.bin").open("wb") as f:
    for t, s in sorted(same):
        f.write(bytes((t, s)))
print("same-side source/target pairs", sorted(same))
print("exported", len(named), "source projections")
