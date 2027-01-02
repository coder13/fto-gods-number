"""Small physical audit of B09Product. Requires the reviewed native model."""
import os
import itertools
from functools import lru_cache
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
for depth in range(1, 6):
    nxt = []
    for p in frontier:
        for m in alphabet:
            q = bytes(p[i] for i in moves[m])
            if q not in seen:
                seen[q] = seen[p] + (m,)
                nxt.append(q)
    frontier = nxt
    layers.append(len(nxt))

heads = [head[:6] + a + head[8:9] + b + head[11:12] + c + head[15:]
         for a, b, c in itertools.product(((7,12), (12,7)), ((6,11), (11,6)),
                 ((4,6), (6,4), (12,6,12), (14,4,14)))]
assert len(heads) == 16
by_head = []
by_head4 = []
priced = {}
for h in heads:
    points = set()
    points4 = set()
    for w in seen.values():
        if len(w) + len(h) > 21:
            continue
        raw = run(run(frame, w), back(h))
        assert run(raw, h + back(w)) == frame
        selected = act(raw, group[11 * 48 + 37])
        assert bytes(selected[i] for i in slots) == palette
        points.add(selected)
        price = len(h) + len(w)
        priced[selected] = min(priced.get(selected, 22), price)
        if len(w) <= 4:
            points4.add(selected)
    assert len(points4) == sum(layers[:5])
    by_head.append(points)
    by_head4.append(points4)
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
# Each selected state is in the same literal slice. Any symmetry
# identifying two such states must send that slice's site readings to
# the specified palette. Index all 576 actions by their required readings.
lookup = {}
for g in group:
    p, c = g
    ix = tuple(p[i] for i in slots)
    val = bytes(c.index(v) for v in palette)
    lookup.setdefault(ix, {}).setdefault(val, []).append(g)

@lru_cache(maxsize=None)
def canonical(s):
    images = [act(s, g) for ix, tab in lookup.items()
              for g in tab.get(bytes(s[i] for i in ix), ())]
    assert images
    return min(images)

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
prior = {canonical(s) for xs in by_head4[8:12] for s in xs}
short = {canonical(s) for j, xs in enumerate(by_head4) if j % 4 < 2 for s in xs}
print("Previous four-head classes:", len(prior))
print("Additional vs four heads:", len(canon - prior))
print("Length-16 heads with tail ≤4:", len(short))
product4 = {canonical(s) for xs in by_head4 for s in xs}
print("All heads with tail ≤4:", len(product4))
print("Additional via fifth tail move:", len(canon - product4))
best = {}
for s, d in priced.items():
    c = canonical(s)
    best[c] = min(best.get(c, 22), d)
from collections import Counter
print("Minimum exhibited cost histogram:", dict(sorted(Counter(best.values()).items())))

# Negative control: replace the B tail by the opposite checkerboard.
# This tests only the fixed selector and the sixteen charged heads.
opposite = [m for m in range(16) if m not in alphabet]
a_seen = {bytes(range(60)): ()}
frontier = list(a_seen)
for depth in range(1, 6):
    nxt = []
    for p in frontier:
        for m in opposite:
            q = bytes(p[i] for i in moves[m])
            if q not in a_seen:
                a_seen[q] = a_seen[p] + (m,)
                nxt.append(q)
    frontier = nxt
p, c = group[565]
def pull(w, i):
    for m in reversed(w):
        i = moves[m][i]
    return i
hits = {}
for h in heads:
    ix = [pull(back(h), p[i]) for i in slots]
    for perm, w in a_seen.items():
        if len(w) + len(h) <= 21 and all(
                c[frame[perm[j]]] == palette[i] for i, j in enumerate(ix)):
            hits[len(w)] = hits.get(len(w), 0) + 1
print("Opposite-board qualifying head/action pairs by tail length:", hits)
