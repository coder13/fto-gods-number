"""Check the center normal-form recurrence against explicit short words."""
from collections import Counter
from pathlib import Path
import os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, frames, step

started = time.monotonic()
axes = [(i, j) for i in range(8) for j in range(i+1, 8)
        if step(moves[i], moves[j]) == step(moves[j], moves[i])]
assert len(axes) == 4 and sorted(i for a in axes for i in a) == list(range(8))
factors = []
for a, b in axes:
    x = [((m,), moves[m]) for m in (a, a+8, b, b+8)]
    x += [((i, j), step(moves[i], moves[j]))
          for i in (a, a+8) for j in (b, b+8)]
    factors.append(x)
single = list(moves)
double = [p for f in factors for w, p in f if len(w) == 2]
def act(x, p):
    return bytes(x[p[j]-36] for j in range(36, 60))
goals = Counter(f[36:] for f in frames)
assert len(goals) == 12 and set(goals.values()) == {1}

# Enumerate reduced words in the free product of the four axis groups.
brute = [Counter() for _ in range(5)]
def visit(x, last, depth):
    brute[depth][x] += 1
    for axis, factor in enumerate(factors):
        if axis == last:
            continue
        for word, p in factor:
            if depth+len(word) <= 4:
                visit(act(x, p), axis, depth+len(word))
for f in frames:
    visit(f[36:], -1, 0)

def shift(dst, src, permutations, sign=1):
    for x, n in src.items():
        for p in permutations:
            dst[act(x, p)] += sign*n
layers = [goals]
coef = (1, 2, -3, -4, 4)
for n in range(1, 5):
    cur = Counter()
    for offset, c in ((1, -2), (2, -13), (3, -12), (4, 12)):
        if n >= offset:
            for x, v in layers[n-offset].items():
                cur[x] += c*v
    shift(cur, layers[n-1], single)
    if n >= 2:
        shift(cur, layers[n-2], single)
        shift(cur, layers[n-2], double, -1)
    for x, v in goals.items():
        cur[x] += coef[n]*v
    cur = Counter({x: v for x, v in cur.items() if v})
    assert all(v > 0 for v in cur.values()) and cur == brute[n]
    layers.append(cur)

# Cumulative generating function is the spherical series divided by 1-t.
cumulative = [goals]
for n in range(1, 5):
    cur = Counter()
    for offset, c in ((1, -2), (2, -13), (3, -12), (4, 12)):
        if n >= offset:
            for x, v in cumulative[n-offset].items():
                cur[x] += c*v
    shift(cur, cumulative[n-1], single)
    if n >= 2:
        shift(cur, cumulative[n-2], single)
        shift(cur, cumulative[n-2], double, -1)
    for x, v in goals.items():
        cur[x] += (1, 3, 0, -4, 0)[n]*v
    cur = Counter({x: v for x, v in cur.items() if v})
    expected = sum(brute[:n+1], Counter())
    assert cur == expected and all(v > 0 for v in cur.values())
    cumulative.append(cur)
print("Cumulative recurrence matches explicit normal forms through depth 4.",
      "Totals", [sum(c.values()) for c in cumulative])
