"""Verify the native provenance for GuardBoundaryControl.lean.

Arguments are guard219/model.json, guard221/ext12-color.json,
the physical export TSV, and lower/h200/results/single-target/A.tsv.
"""
import json
import sys
from pathlib import Path

model, plan, export, control = map(Path, sys.argv[1:])
m = json.loads(model.read_text())
p = json.loads(plan.read_text())
moves = [bytes.fromhex(x) for x in m["moves"]]
_, state, _ = control.read_text().split()
x = bytes.fromhex(state)
for move in (0, 3):
    x = bytes(x[i] for i in moves[move])
actions = {}
for line in export.read_text().splitlines():
    r, c, pos, col = line.split("\t")
    actions[int(r), int(c)] = (bytes(map(int, pos.split(","))),
                               bytes(map(int, col.split(","))))
pos, col = actions[8, 15]
y = bytes(col[x[pos[i]]] for i in range(60))
row = p["rows"][6]
assert row["side"] == 0
sites = sorted(i for f in (3, 4, 6, 7) for i in range(36 + 3*f, 39 + 3*f))
target = bytes.fromhex(row["color_orbits"][0]["representative"])
assert bytes(y[i] for i in sites) == target == bytes([39,39,40,39,40,42,40,43,42,42,43,43])
print("A → [0,3] → paired action (8,15) → selected row 6, orbit 0")
