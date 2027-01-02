"""Compare native site/color actions with the physical Lean export.

Usage: python3 check_symmetry_export.py model.json lean-export.tsv
This is a finite data audit, not a kernel theorem about the native file.
"""
import json
import sys
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text())
physical = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    r, c, p, q = line.split("\t")
    key = (int(r), int(c))
    assert key not in physical
    physical[key] = (bytes(map(int, p.split(","))), bytes(map(int, q.split(","))))
native = [tuple(bytes.fromhex(x) for x in g) for g in model["group"]]
assert len(native) == len(set(native)) == len(physical) == 576
assert all(len(p) == len(q) == 60 and set(p) == set(q) == set(range(60))
           for p, q in physical.values())
assert set(native) == set(physical.values())
print("576/576 native paired actions match the Lean physical export")
