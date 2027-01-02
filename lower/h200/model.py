"""Read the native 60-site model, produce the group and generate legal witnesses."""
from collections import deque
from functools import lru_cache
from operator import itemgetter
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/'lean/Fto/Data.lean'
GEN = ROOT/'lean/Fto/Generators.lean'


def require(cond, why):
    if not cond:
        raise ValueError(why)


def literals(path):
    return [int(x, 16).to_bytes(60, "little") for x in
            re.findall("0x[0-9a-f]+", path.read_text())]


solved, *rows = literals(DATA)
moves, rotations = rows[:16], rows[16:]
identity = bytes(range(60))
require(len(rotations) == 12, 'frame count')


def step(s, p):
    return bytes(s[j] for j in p)


def parity(p):
    return sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2


def play(s, w):
    for m in w:
        s = step(s, moves[m])
    return s


def undo(w):
    return [m ^ 8 for m in reversed(w)]


frames = [step(solved, p) for p in rotations]
require(len(set(f[24:] for f in frames)) == 12 and frames[0] == solved, 'frame separation')
require(all(parity(p[24:36])==0 for p in rows), 'edge parity')
for m, p in enumerate(moves):
    require(step(p, moves[m ^ 8]) == identity and step(p, p) == moves[m ^ 8], 'turn law')
    require(sorted(p[:24]) == list(range(24)) and
            sorted(p[24:36]) == list(range(24, 36)), 'projection')
allow = bytes(int(i % 8 != j % 8 and (i % 8 < j % 8 or
              step(p, q) != step(q, p))) for i, p in enumerate(moves)
              for j, q in enumerate(moves))


@lru_cache(None)
def group_actions():
    raw = literals(GEN)
    gens = list(zip(raw[:6], raw[6:12]))
    require(len(raw) == 24, 'generator count')
    group = [(identity, identity)]
    seen = set(group)
    for p, c in group:
        for a, b in gens:
            h = step(p, a), step(b, c)
            if h not in seen:
                seen.add(h)
                group.append(h)
    require(len(group) == 576, 'group order')
    return tuple(group)


@lru_cache(None)
def tables():
    group = group_actions()
    pairs, inv = set(), []
    encoded = bytearray(allow)
    for p in moves:
        encoded.extend(j - 24 for j in p[24:])
    for f in frames:
        encoded.extend(j - 24 for j in f[24:])
    for p, c in group:
        require(bytes(sorted(p)) == identity and bytes(sorted(c)) == identity, 'bijection')
        a, b = (bytes(x.index(i) for i in identity) for x in (p, c))
        inv.append(group.index((a, b)))
        require(parity(p[24:36])==parity(c[24:36]), 'edge action parity')
        # All goal/first-move pairs are images of (0,0).
        turns = [moves.index(step(a, step(m, p))) for m in moves]
        targets = [frames.index(step(c, step(f, p))) for f in frames]
        pairs.add((targets[0], turns[0]))
        for x in p, c:
            require(sorted(x[24:36]) == list(range(24, 36)) and
                    sorted(x[36:]) == list(range(36, 60)), 'action projection')
            encoded.extend(j - 24 for j in x[24:])
    require(len(pairs) == 192, 'transitivity')
    for i in inv:
        encoded.extend(i.to_bytes(2, 'little'))
    return bytes(encoded)


@lru_cache(None)
def corner_tree():
    # Seed returns every noncorner SITE, not just its solved colour.
    seed = [0, 1, 2, 12] * 9
    words = [seed] + [[m] + seed + [m ^ 8] for m in range(16)]
    actions = []
    for w in words:
        p = play(identity, w)
        require(p[24:] == identity[24:], 'return word')
        actions.append((itemgetter(*p[:24]), w))
    paths = {solved[:24]: None}
    todo = deque(paths)
    while todo:
        x = todo.popleft()
        for f, w in actions:
            y = bytes(f(x))
            if y not in paths:
                paths[y] = x, w
                todo.append(y)
    require(len(paths) == 11520, 'corner orbit')
    return paths


def witness(base, corner):
    # Pull desired corner row through base, then prepend a corner-only word.
    row = play(corner + solved[24:], undo(base))[:24]
    parts = []
    paths = corner_tree()
    while paths[row] is not None:
        row, w = paths[row]
        parts.append(w)
    word = [m for w in reversed(parts) for m in w] + list(base)
    require(play(solved, word) == corner + play(solved, base)[24:], 'witness replay')
    return word


@lru_cache(None)
def stabilizer(base):
    start = play(solved, [int(x,16) for x in base] if base != '-' else [])
    stab = []
    images = [set() for _ in moves]
    for p,c in group_actions():
        if step(c,step(start,p))[24:] == start[24:]:
            stab.append((p,c))
            inv = bytes(p.index(i) for i in identity)
            for i,m in enumerate(moves):
                images[i].add(moves.index(step(inv,step(m,p))))
    reps = tuple(i for i,s in enumerate(images) if min(s)==i)
    require(set().union(*(images[i] for i in reps))==set(range(16)), 'first move coverage')
    return tuple(stab), reps


def close_corners(base, covered):
    out = set()
    stab,_ = stabilizer(base)
    for key in sorted(covered):
        if key in out:
            continue
        corner = bytes.fromhex(key)
        for p,c in stab:
            y = step(c,step(corner,p[:24]))
            require(y in corner_tree(), 'stabilizer image')
            out.add(y.hex())
    return out


@lru_cache(None)
def seconds(base):
    """After reducing to first turn 0, take orbits fixing that turn."""
    group, first = stabilizer(base)
    require(first == (0,), 'pair mode needs a transitive first move action')
    reps = set()
    for p,c in group:
        inv = bytes(p.index(i) for i in identity)
        t = tuple(moves.index(step(inv, step(m,p))) for m in moves)
        if t[0] == 0:
            require(t[8] == 8, 'inverse mismatch')
            reps.add(t)
    # Same-face pairs collapse to one turn or the empty word.
    out = tuple(sorted({min(t[m] for t in reps) for m in range(16) if m%8}))
    require({t[m] for m in out for t in reps} == set(range(16))-{0,8}, 'pair coverage')
    return out
