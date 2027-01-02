"""Light arithmetic tightening of target173 using two cumulative suffix caps.

Conditional on the frozen target173 census and its H-stability assumptions.
For each inner cost i, independently bound the number of full H-orbits by
the smaller of the selected-edge-path suffix cap and unrestricted suffix cap.
Do not difference the minimum cumulative bounds into exact-length counts.
"""
import json
import hashlib
from pathlib import Path
from model import allow, group_actions, solved, step, moves, identity

source = (Path(__file__).resolve().parents[2] / "data/pi"
          / "lab/cover/target173/certificate.json")
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "481fb7ad802064a952e446ed782b84001c57b8913e6ed88b43078e62759a4e07"
data = json.loads(raw)
trace = [1]
row = [1] * 16
for length in range(1, 24):
    trace.append(sum(row))
    row = [sum(row[a] * allow[16*a+b] for a in range(16)) for b in range(16)]

# H is transitive on moves and has six orbits on ordered pairs of
# distinct-face moves. A shortest suffix has distinct adjacent faces.
# Burnside counts of labelled prefixes with no adjacent equal faces.
# A shortest labelled suffix has such a prefix. After choosing its H-orbit
# representative, normalize the remaining suffix independently. Shortening
# would contradict shortestness. Try each split as a separate upper bound.
ren = []
for p, c in group_actions():
    if step(c, step(solved, p)) != solved:
        continue
    inv = bytes(p.index(i) for i in identity)
    ren.append([moves.index(step(inv, step(m, p))) for m in moves])
assert len(ren) == 48
assert all((a % 8 == b % 8) == (r[a] % 8 == r[b] % 8)
           for r in ren for a in range(16) for b in range(16))
prefix_fixed = []
for r in ren:
    fixed = [a for a in range(16) if r[a] == a]
    counts = [1, len(fixed)]
    v = [int(a in fixed) for a in range(16)]
    for k in range(2, 12):
        v = [sum(v[a] for a in fixed if a % 8 != b % 8)
             if b in fixed else 0 for b in range(16)]
        counts.append(sum(v))
    prefix_fixed.append(counts)
prefix_orbits = [sum(row[k] for row in prefix_fixed) // 48 for k in range(12)]
assert all(sum(row[k] for row in prefix_fixed) % 48 == 0 for k in range(12))
unrestricted = [min(prefix_orbits[k] * trace[q-k]
                    for k in range(min(q, 11) + 1))
                for q in range(24)]
# The old bound used the six orbits on distinct-face pairs.
assert prefix_orbits[1:3] == [1, 6]

# Opposite faces commute in four disjoint pairs. A reduced trace is a
# sequence of nonempty axis blocks, with distinct consecutive axes. A block
# contains one signed turn or two signed turns on opposite faces, unordered.
faces = [(a, b) for a in range(8) for b in range(a+1, 8)
         if all(step(moves[a+x], moves[b+y]) == step(moves[b+y], moves[a+x])
                for x in (0, 8) for y in (0, 8))]
assert faces == [(0, 7), (1, 6), (2, 3), (4, 5)]
blocks = []
for a, b in faces:
    blocks.append([frozenset([m]) for m in (a, a+8, b, b+8)] +
                  [frozenset([a+x, b+y]) for x in (0, 8) for y in (0, 8)])

fixed_traces = []
for r in ren:
    # A fixed trace must have each axis block fixed as an unordered set.
    fixed = [[sum(frozenset(r[m] for m in block) == block
                  for block in axis if len(block) == size)
              for size in (1, 2)] for axis in blocks]
    ending = [[0]*4 for _ in range(24)]
    for q in range(1, 24):
        for axis in range(4):
            for size in (1, 2):
                if size > q:
                    continue
                prior = (1 if size == q else
                         sum(ending[q-size][b] for b in range(4) if b != axis))
                ending[q][axis] += fixed[axis][size-1] * prior
    fixed_traces.append([1] + [sum(ending[q]) for q in range(1, 24)])
assert fixed_traces[ren.index(list(range(16)))] == trace
assert all(sum(row[q] for row in fixed_traces) % 48 == 0 for q in range(24))
trace_orbits = [sum(row[q] for row in fixed_traces) // 48 for q in range(24)]
unrestricted = [min(a, b) for a, b in zip(unrestricted, trace_orbits)]
inner = [0] * 24
for j, n in enumerate(data["early"] + data["split"][12:]):
    for cost, count in [(0, 1), (9, 16), (18, 208)]:
        if j + cost <= 23:
            inner[j+cost] += n * count

for s, result in data["rows"].items():
    selected = result["tail"]
    total = 0
    a = b = 0
    cumul = []
    for x, y in zip(selected, unrestricted):
        a += x
        b += y
        cumul.append(min(a, b))
    for i, n in enumerate(inner):
        total += n * cumul[23-i]
    total += result["identity_extra"] + result["positive_extra"]
    print(s, total, f"{100*total/data['census']:.7f}%")
