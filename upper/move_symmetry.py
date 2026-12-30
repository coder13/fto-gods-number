"""Run python3 upper/move_symmetry.py from the repository root.

Consider a bijection on legal spatial positions taking solved to a goal and
intertwining each directed move with a fixed directed move. Its move map
preserves all product orders by conjugacy. Its value on solved and its move
map determine it on the entire orbit of solved, by following any word.

Every possible pair (move map, image of solved) is already represented by
the six transformations of Fto.Orbit. This argument concerns fixed move
maps only. It does not classify unlabelled graph automorphisms, including
maps that choose a new frame depending on the position.
"""
import re
from math import lcm
from pathlib import Path


def tables(name):
    text = (Path(__file__).resolve().parents[1] / 'lean/Fto' / name).read_text()
    return [bytes.fromhex(s)[::-1] for s in re.findall(r'0x([0-9a-f]+)', text)]


def compose(p, q):
    return bytes(p[i] for i in q)


def order(p):
    seen = set()
    result = 1
    for i in range(len(p)):
        if i not in seen:
            start = i
            length = 0
            while i not in seen:
                seen.add(i)
                length += 1
                i = p[i]
            assert i == start
            result = lcm(result, length)
    return result


solved, *rows = tables('Data.lean')
moves = rows[:16]
goals = [compose(solved, p) for p in rows[16:]]
assert len(set(goals)) == 12 and goals[0] == solved
assert len(set(moves)) == 16
assert all(sorted(p) == list(range(60)) for p in rows)
# Every two sites differ in at least one of 17 ordinary legal positions.
# Hence a permutation acting trivially on all legal positions fixes every
# site. Orders computed on sites are exact even with indistinct centres.
sample = [solved] + [compose(solved, p) for p in moves]
assert len(set(zip(*sample))) == 60
pair = [[order(compose(p, q)) for q in moves] for p in moves]


def extensions(prefix=b''):
    i = len(prefix)
    if i == 16:
        yield prefix
        return
    for j in range(16):
        if j not in prefix and all(pair[i][a] == pair[j][b] for a, b in enumerate(prefix)):
            yield from extensions(prefix + bytes([j]))


def triple(i, j, k):
    return order(compose(moves[i], compose(moves[j], moves[k])))


candidates = list(extensions())
assert len(candidates) == 96
assert (triple(0, 1, 2), triple(8, 9, 10)) == (24, 30)
allowed = {p for p in candidates if triple(*p[:3]) == triple(0, 1, 2)}
assert len(allowed) == 48

data = tables('Generators.lean')
assert len(data) == 24
generators = list(zip(data[:6], data[6:12], data[12:18], data[18:]))
for sites, colors, m, f in generators:
    for p, n in zip((sites, colors, m, f), (60, 60, 16, 12)):
        assert sorted(p) == list(range(n))
    for i in range(16):
        assert compose(moves[i], sites) == compose(sites, moves[m[i]])
    for i in range(12):
        assert compose(colors, compose(goals[i], sites)) == goals[f[i]]

seen = set()
stack = [(bytes(range(16)), 0)]
while stack:
    p, i = stack.pop()
    if (p, i) not in seen:
        seen.add((p, i))
        stack.extend((compose(m, p), f[i]) for _, _, m, f in generators)
assert seen == {(p, i) for p in allowed for i in range(12)}
print("pair-order candidates", len(candidates), "after triple", len(allowed))
print("realized (move map, solved frame) pairs", len(seen))
