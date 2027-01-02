"""Count a binary relaxation of accepted physical heads through ten."""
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



from itertools import combinations

frame = bytes(rows[19])
p, c = group[565]
sites = sorted(p[i] for i in slots)
index = {s: i for i, s in enumerate(sites)}
perms = [[index[moves[m][j]] for j in sites] for m in range(16)]
wanted = dict((p[i], c.index(v)) for i, v in zip(slots, palette))
start = [frame[j] for j in sites]
target = [wanted[j] for j in sites]
colors = sorted(set(start) | set(target))
assert colors == [39, 40, 42, 43]
assert all(start.count(x) == target.count(x) == 3 for x in colors)

def mask(values, chosen):
    return sum(1 << i for i, x in enumerate(values) if x in chosen)

transitions = {}
def successors(x):
    if x not in transitions:
        transitions[x] = [sum(((x >> p[j]) & 1) << j for j in range(12))
                          for p in perms]
    return transitions[x]

best = None
for pair in combinations(colors[1:], 1):
    chosen = {colors[0], pair[0]}
    a, b = mask(start, chosen), mask(target, chosen)
    counts = {a: 1}
    hits = [int(a == b)]
    for _ in range(10):
        nxt = {}
        for x, count in counts.items():
            for y in successors(x):
                nxt[y] = nxt.get(y, 0) + count
        counts = nxt
        hits.append(counts.get(b, 0))
    total = sum(hits)
    print("Colors:", sorted(chosen), "counts by length:", hits, "total:", total)
    best = total if best is None else min(best, total)
assert best == 1153448988
print("Optimistic literal-state capacity:", best * 933120)
