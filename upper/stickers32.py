"""Independent 72-sticker geometry check of the published catalogue.

Uses only the Python standard library. No solver moves, native indices, Lean
tables, or precomputed target data. The 27 example words and the catalogue
are inputs to check. This does not establish coverage of omitted positions.
"""
from collections import Counter, deque
from itertools import permutations, product
from operator import itemgetter
from pathlib import Path

RESULTS = Path(__file__).resolve().parent/'results'
FACES = ['U','R','L','F','B','BR','BL','D']
NORMALS = list(product((1,-1),repeat=3))
A = {0,3,5,6}
SOLVED = bytes(i//9 for i in range(72))

# Sticker centroids on |x|+|y|+|z| = 9. Within each face, list corners,
# opposite edges, and centres in axis order, three of each kind.
POINTS = [tuple(v*(a if j == axis else b) for j,v in enumerate(n))
          for n in NORMALS for a,b in [(7,1),(1,4),(5,2)] for axis in range(3)]
INDEX = {p:i for i,p in enumerate(POINTS)}


def moves():
    out = {}
    for n, face in zip(NORMALS,FACES):
        dest = []
        for v in POINTS:
            x,y,z = (k*m for k,m in zip(v,n))
            if x+y+z > 3:
                turn = (y,z,x) if n[0]*n[1]*n[2] > 0 else (z,x,y)
                v = tuple(k*m for k,m in zip(turn,n))
            dest.append(INDEX[v])
        assert sorted(dest) == list(range(72)) and all(dest[dest[dest[i]]] == i for i in dest)
        out[face] = [dest.index(i) for i in range(72)]
        out[face+"'"] = dest
    return out


def frames():
    # All orientation-preserving signed permutations that keep the two classes.
    for perm in permutations(range(3)):
        if perm not in [(0,1,2),(1,2,0),(2,0,1)]:
            continue
        for i in sorted(A):
            n = NORMALS[i]
            yield [INDEX[tuple(n[k]*v[perm[k]] for k in range(3))] for v in POINTS]


# Keep both stickers of every edge, plus the A centres.
VIEW = [i for i in range(72) if 3 <= i%9 < 6 or (i//9 in A and i%9 >= 6)]
READ = itemgetter(*VIEW)


def targets(turns, rotations):
    rules = []
    for move in turns.values():
        cuts = []
        for f in sorted(A):
            ring = list(range(9*f+3,9*f+9))
            if any(move[i] != i for i in ring) and not all(move[i] != i for i in ring):
                for active in [False,True]:
                    cuts.append([VIEW.index(i) for i in ring if (move[i] != i) == active])
        assert len(cuts) in (0,6) and all(len(t) == 3 for t in cuts)
        rules.append((itemgetter(*(VIEW.index(move[i]) for i in VIEW)),cuts))
    start = bytes(READ(SOLVED))
    reached = {start}
    queue = deque([start])
    while queue:
        s = queue.popleft()
        for action, cuts in rules:
            if all(s[a] == s[b] == s[c] for a,b,c in cuts):
                dest = bytes(action(s))
                if dest not in reached:
                    queue.append(dest)
                    reached.add(dest)
    assert len(reached) == 37260
    full = set()
    for r in rotations:
        rotate = itemgetter(*(VIEW.index(r[i]) for i in VIEW))
        full.update(bytes(rotate(s)) for s in reached)
    assert len(full) == 447120
    print('Trapezoid configurations',len(reached),'with rotations',len(full))
    return full


def verify():
    turns, rotations = moves(), list(frames())
    table = targets(turns,rotations)
    actions = {m:itemgetter(*p) for m,p in turns.items()}
    goals = {tuple(SOLVED[i] for i in r) for r in rotations}
    assert len(goals) == 12
    seeds = set()
    for row in (RESULTS/'destinations.log').read_text().splitlines():
        label, slot, digits, *word = row.split()
        end = tuple(SOLVED)
        for m in word:
            end = actions[m](end)
        assert end == tuple(map(int,digits)) and bytes(READ(end)) in table, label
        seeds.add(slot)
    assert len(seeds) == 27
    lengths, seen = Counter(), set()
    with (RESULTS/'run32/points.tsv').open() as data:
        for i, row in enumerate(data):
            digits, *word = row.split()
            assert len(digits) == 72 and digits not in seen and 10 <= len(word) <= 32
            seen.add(digits)
            state = tuple(map(int,digits))
            for m in word[:10]:
                state = actions[m](state)
            assert bytes(READ(state)) in table, ('entrance',i)
            for m in word[10:]:
                state = actions[m](state)
            assert state in goals, ('solution',i)
            lengths[len(word)] += 1
    assert len(seen) == 110361
    print('Seed words',len(seeds),'distinct starts',len(seen))
    print('All ten-turn entrances and solutions verified',sorted(lengths.items()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    verify()
