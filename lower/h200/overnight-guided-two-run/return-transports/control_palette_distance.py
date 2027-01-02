"""Find the nearest center projection of the existing 23-turn control.

The resulting full state lies in each named slice. Its lower bound is
conditional on the project's native depth-22 exclusion for the control.
"""
from collections import deque
from pathlib import Path
import json, os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, frames, play, undo, group_actions
from global_checker_guard_slice_seeds import S, transform
from extend23 import check, rename

t = time.monotonic()
control = bytes.fromhex((project/"results/single-target/A.tsv").read_text().split()[1])
word = [int(c, 16) for c in json.loads((project/"results/single-target/A23.json").read_text())["result"]["scramble"]]
assert len(word) == 23
check(control, undo(word), 23)
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
colors = (39, 40, 42, 43)
raw = (root/"center-codes.bin").read_bytes()
import struct
codes = struct.unpack("<369600I", raw)
targets = named + [bytes(colors[(codes[r] >> (2*i)) & 3] for i in range(12)) for r in (2646, 3258)]
assert len(set(targets)) == 26
perms = [tuple(S[0].index(m[j]) for j in S[0]) for m in moves]
seen = {}
queue = deque()
for gi, (p, c) in enumerate(group_actions()):
    x = transform(control, p, c)
    q = bytes(x[j] for j in S[0])
    if set(q) != set(colors) or q in seen:
        continue
    seen[q] = (None, gi)
    queue.append(q)
roots = len(seen)
assert roots > 0
while queue and not all(q in seen for q in targets):
    q = queue.popleft()
    for mi, p in enumerate(perms):
        nxt = bytes(q[i] for i in p)
        if nxt not in seen:
            seen[nxt] = (q, mi)
            queue.append(nxt)
assert all(q in seen for q in targets)
rows = []
for i, q in enumerate(targets):
    path = []
    while seen[q][0] is not None:
        q, mi = seen[q]
        path.append(mi)
    gi = seen[q][1]
    path.reverse()
    p, c = group_actions()[gi]
    x = play(transform(control, p, c), path)
    assert bytes(x[j] for j in S[0]) == targets[i]
    sol = undo(path) + rename(p, undo(word))
    assert check(x, sol, 23+len(path)) in frames
    rows.append(dict(target_index=i, palette=targets[i].hex(), distance_from_control=len(path),
                     conditional_max_distance_lower_bound=23-len(path), symmetry=gi,
                     control_to_slice="".join(format(m, "x") for m in path), state=x.hex()))
out = dict(scope="Nearest center-only route from any symmetry image of the 23-turn control. "
                 "The distance lower bound for the resulting full state depends on the native A22 exclusion.",
           distinct_root_palettes=roots, visited=len(seen), rows=rows, seconds=time.monotonic()-t)
(root/"control-palette-distance.json").write_text(json.dumps(out, indent=2)+"\n")
print("distance histogram", {d: sum(r["distance_from_control"] == d for r in rows)
      for d in sorted({r["distance_from_control"] for r in rows})}, "seconds", out["seconds"], flush=True)
