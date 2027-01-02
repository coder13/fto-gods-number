"""Export inverse center maps for repairing the restricted projection holes."""
from pathlib import Path
import json, os, struct, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, group_actions
from global_checker_guard_slice_seeds import S, inv

source_colors = (39, 40, 42, 43)
target_colors = (36, 37, 38, 41)
actions = []
for p, c in group_actions():
    if p[S[1][0]] not in S[0]:
        continue
    hp = inv(p)
    for m in moves:
        pos = [m[hp[j]] for j in S[1]]
        assert set(pos) == set(S[0])
        perm = bytes(pos.index(j) for j in S[0])
        cmap = bytes(source_colors.index(c[v]) for v in target_colors)
        actions.append(perm + cmap)
assert len(actions) == 4608
(root/"center-repair-actions.bin").write_bytes(b"".join(actions))
native = json.loads((root/"center-source-cover.json").read_text())["targets"]
holes = [(r["slice"], i) for r in native for i in r["unowned_ranks"]]
assert len(holes) == 864
with (root/"center-repair-holes.bin").open("wb") as f:
    for row in holes:
        f.write(struct.pack("<2I", *row))

# Same-side maps can choose the source opposite palette freely.
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
digit = {v: i for i, v in enumerate(source_colors)}
same = set()
targets = sorted({s for s, _ in holes})
for p, c in group_actions():
    if p[S[0][0]] not in S[0]:
        continue
    hp = inv(p)
    for m in moves:
        pos = [m[hp[j]] for j in S[0]]
        assert set(pos) == set(S[0])
        for s in targets:
            x = {pos[i]: c[named[s][i]] for i in range(12)}
            code = sum(digit[x[j]] << (2*i) for i, j in enumerate(S[0]))
            same.add((rank[code], s))
with (root/"center-repair-same.bin").open("wb") as f:
    for row in sorted(same):
        f.write(struct.pack("<2I", *row))
print("exported", len(actions), "swap actions,", len(holes), "holes,", len(same), "same-side pairs")
