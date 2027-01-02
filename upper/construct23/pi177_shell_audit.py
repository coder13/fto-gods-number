"""Cross-check Pi177 holes against the existing Lean A-shell table in B frame.

Uses only frozen Pi177 words and the Lean table, not a new search. The
negative lookups are computational checks, not Lean nonmembership proofs.
"""
from pathlib import Path
from collections import Counter
import json
import re
import sys
import hashlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import identity, moves, literals, GEN, step, play, undo

DATA = Path(__file__).with_name("pi177")
P = literals(GEN)[5]
assert step(P, P) == identity
assert all(step(P, step(moves[b], P)) == moves[a]
           for a, b in zip((0, 1, 2, 5), (3, 4, 7, 6)))

source = (ROOT / "lean/Fto/ShellData.lean").read_text()
page_text = source.split("def page ", 1)[1].split("def mask ", 1)[0]
pages = [int(s, 16) for s in re.findall(r"0x[0-9a-f]+", page_text)]
assert len(pages) == 720
rows = [(pages[c // 16] >> (1051 * (c % 16))) & ((1 << 1051) - 1)
        for c in range(11520)]
index = {r % (1 << 48): c for c, r in enumerate(rows)}
assert len(index) == 11520
tips = list(int("130a07110e03170801150c05", 16).to_bytes(12, "little"))
def sites(s, n):
    return list(int(s, 16).to_bytes(n, "little"))

tip_copies = [tips, sites("100b04120f00140902160d06", 12),
              sites("3b3a393837363231302f2e2d", 12)]
rings = sites("221e1d201a18211f1c231b19", 12)
ring_copies = [rings, sites("3435332b2c2a282927252624", 12)]
assert sorted(sum(tip_copies + ring_copies, [])) == list(range(60))

def coords(p):
    q = step(P, step(p, P))
    corner = sum(tips.index(q[j]) << (4*i) for i, j in enumerate(tips))
    c = index[corner]
    e = sum(rings[3*f:3*f+3].index(q[rings[3*f]]) * 3**f for f in range(4))
    # Confirm the complete labelled action, not only the two projections.
    for copy in tip_copies:
        assert all(q[copy[i]] == copy[(corner >> (4*i)) & 15] for i in range(12))
    for copy in ring_copies:
        assert all(q[copy[3*f+j]] == copy[3*f+(j+e//3**f)%3]
                   for f in range(4) for j in range(3))
    return c, e

def hit(p, radius):
    c, e = coords(p)
    return bool(rows[c] >> (160 + 81*radius + e) & 1) if radius < 11 else True

for m in (3, 4, 7, 6, 11, 12, 15, 14):
    assert hit(moves[m], 1), ("generator control", m)

bags = json.loads((DATA / "bags.json").read_text())
cert = {r["v"]: r for r in json.loads((DATA / "certificates.json").read_text())}
suffix = {}
for line in (DATA / "repairs.tsv").read_text().splitlines()[1:]:
    v, pre, rank, raw, repair, cost = line.split()
    pre = "" if pre == "-" else pre
    key = v, int(rank)
    word = raw[len(pre+v):]
    assert suffix.setdefault(key, word) == word

def act(w):
    return play(identity, [int(c, 16) for c in w])

counts = Counter()
for v, ws in bags.items():
    holes = set(cert[v]["holes"])
    for rank in sorted(holes):
        s = suffix[v, rank]
        for w in ws:
            rel = step(act("".join(format(x, "x") for x in undo(
                [int(c, 16) for c in w]))), act(v+s))
            counts["hole_queries"] += 1
            counts["hole_hits"] += int(hit(rel, 8))
    for line in (DATA / "repairs.tsv").read_text().splitlines()[1:]:
        vv, pre, rank, raw, repair, cost = line.split()
        if vv != v or pre != "-":
            continue
        s = suffix[v, int(rank)]
        assert hit(act(s[:8]), 8), ("positive control", v, rank)
        counts["positive_controls"] += 1

assert counts["hole_queries"] == 2304 and counts["hole_hits"] == 0
assert counts["positive_controls"] == 128
print(json.dumps({
    "counts": dict(counts),
    "shell_data_sha256": hashlib.sha256(source.encode()).hexdigest(),
    "scope": "Native lookup of frozen Pi177 hole ranks in Lean ShellData radius 8. "
             "Positive controls truncate the unprefixed suffix to eight moves. "
             "No exhaustive Lean nonmembership theorem or global claim."
}, indent=2))
