"""Search a twelve-site projection for the five-turn physical head."""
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


frame = bytes(rows[19])
p, c = group[565]
sites = sorted(p[i] for i in slots)
index = {s: i for i, s in enumerate(sites)}
assert all(moves[m][j] in index for m in range(16) for j in sites)
start = tuple(frame[j] for j in sites)
target = dict((p[i], c.index(v)) for i, v in zip(slots, palette))
target = tuple(target[i] for i in sites)
perms = [[index[moves[m][j]] for j in sites] for m in range(16)]
alphabet = [m for m in range(16) if m % 8 in (3,4,6,7)]
assert all(tuple(start[i] for i in perms[m]) == start for m in alphabet)
seen = {start: ()}
frontier = [start]
for depth in range(1, 6):
    nxt = []
    for s in frontier:
        for m, perm in enumerate(perms):
            t = tuple(s[i] for i in perm)
            if t not in seen:
                seen[t] = seen[s] + (m,)
                nxt.append(t)
    frontier = nxt
    if target in seen:
        outward = seen[target]
        head = back(outward)
        assert head == (13,9,13,9,10)
        print("Projected distance:", depth, "head:", head, "visited:", len(seen))
        break
else:
    raise AssertionError("No head within five turns")
