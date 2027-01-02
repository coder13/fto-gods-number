"""Small physical audit of B09VariableTail. Requires the reviewed native model."""
import os
import re
from pathlib import Path

repo = Path(__file__).resolve().parents[2]
audit = Path(os.environ.get("FTO_B03_AUDIT", str(
    (Path(__file__).resolve().parents[2] / 'docs/review'))))
rows = [list(map(int, x.split())) for x in
        (audit / "upper-here/model.txt").read_text().splitlines()]
moves, slots = [bytes(x) for x in rows[:16]], rows[30]
palette = bytes(rows[607 + 12])
symtext = (repo / "lean/Fto/Symmetry.lean").read_text()

def table(name):
    data = symtext.split("def " + name + " : Array Row := #[")[1].split("\n]")[0]
    return [(int(x, 16).to_bytes(60, "little"), int(y, 16).to_bytes(60, "little"))
            for x, y in re.findall(r"⟨(0x[0-9a-f]+),\s*(0x[0-9a-f]+)", data)]

group = [(bytes(c[r[i]] for i in range(60)), cc)
         for r, _ in table("rotations") for c, cc in table("relabelings")]

def act(s, g):
    p, c = g
    return bytes(c[s[p[i]]] for i in range(60))

def run(s, w):
    for m in w:
        s = bytes(s[i] for i in moves[m])
    return s

def back(w):
    return tuple(m ^ 8 for m in reversed(w))

head = (6,5,6,8,11,5,12,7,0,6,11,8,12,6,12,10,0)
base = bytes.fromhex((audit / "followup/B09.tsv").read_text().split()[1])
import json
word = json.loads((audit / "followup/B-positive.json").read_text())["B09"]
frame = run(base, tuple(int(x,16) for x in word))
assert run(frame, back(tuple(int(x,16) for x in word))) == base
assert len(head) == 17

# Enumerate distinct labelled B actions, retaining shortest words through 4.
alphabet = [m for m in range(16) if m % 8 in (3,4,6,7)]
identity = bytes(range(60))
seen = {identity: ()}
frontier = [identity]
layers = [1]
for depth in range(1, 5):
    nxt = []
    for p in frontier:
        for m in alphabet:
            q = bytes(p[i] for i in moves[m])
            if q not in seen:
                seen[q] = seen[p] + (m,)
                nxt.append(q)
    frontier = nxt
    layers.append(len(nxt))

heads = [head[:12] + w + head[15:] for w in
         ((4,6), (6,4), (12,6,12), (14,4,14))]
by_head = []
for h in heads:
    points = set()
    for w in seen.values():
        raw = run(run(frame, w), back(h))
        assert run(raw, h + back(w)) == frame
        selected = act(raw, group[11 * 48 + 37])
        assert bytes(selected[i] for i in slots) == palette
        points.add(selected)
    assert len(points) == len(seen)
    by_head.append(points)
points = set().union(*by_head)

# Compare against the five previously selected B03-supply representatives.
lean = (repo / "upper/construct23/B03TargetSupply.lean").read_text()
receipts = re.findall(r"⟨\[([\d,]*)\],(\d+),\((\d+),(\d+)\),\((\d+),(\d+)\),\d+⟩", lean)
assert len(receipts) == 81
receipts = receipts[:80]
root = bytes.fromhex(json.loads((audit / "followup/B-selected-controls.json").read_text())[0]["from_B"])
old = set()
for j in (0,16,32,48,64):
    w, _, _, _, a, b = receipts[j]
    w = tuple(map(int, w.split(","))) if w else ()
    old.add(act(run(root, w), group[int(a)*48 + int(b)]))
assert len(old) == 5

# Full paired-symmetry deduplication is separate from literal frame counts.
def canonical(s):
    return min(act(s, g) for g in group)

canon = {canonical(s) for s in points}
old_canon = {canonical(s) for s in old}
forced = json.loads((audit / "followup/B03-forced.json").read_text())[0]
y = bytes.fromhex(forced["destination"])
p, c = bytes.fromhex(forced["site"]), bytes.fromhex(forced["color"])
b03 = bytearray(60)
for i in range(60):
    b03[p[i]] = c.index(y[i])
b03_orbit = {act(bytes(b03), g) for g in group}
print("B03 orbit overlap:", len(points & b03_orbit))
print("B action layers:", layers)
print("Per-head distinct framed states:", [len(x) for x in by_head])
print("Distinct selected framed states:", len(points))
print("Literal overlap with previous five:", len(points & old))
print("Per-head full-symmetry classes:", [len({canonical(s) for s in xs}) for xs in by_head])
print("Selected full-symmetry classes:", len(canon))
print("Full-symmetry overlap with previous five:", len(canon & old_canon))
print("Distinct selected classes beyond the five:", len(canon - old_canon))
