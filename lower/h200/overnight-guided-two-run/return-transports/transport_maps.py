"""Export edge-only permutation maps for the existing one-move transport."""
from pathlib import Path
import os, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, group_actions
from global_checker_guard_slice_seeds import S, inv

maps = set()
for p, c in group_actions():
    if p[S[1][0]] not in S[0]:
        continue
    hp, hc = inv(p), inv(c)
    for m in moves:
        pos = bytes(m[hp[j]]-24 for j in range(24, 36))
        col = bytes(hc[j]-24 for j in range(24, 36))
        assert sorted(pos) == sorted(col) == list(range(12))
        maps.add((pos, col))
assert len(maps) == 4608
with (root / "transport-edge-maps.bin").open("wb") as f:
    for pos, col in sorted(maps):
        f.write(pos + col)
print("exported", len(maps), "edge maps")
