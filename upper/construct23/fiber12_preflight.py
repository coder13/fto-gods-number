"""Exact literal fiber intersection of the pinned 15 charged B orbits.
Input is exported by Fiber12Export.lean. No search or GPU is used.
"""
import ast
from collections import deque
from pathlib import Path
import json
import re

here = Path(__file__).resolve().parent
rows = [bytes(ast.literal_eval(x)) for x in
        re.findall(r'\[[^\]]+\]', (here / 'fiber12-input.txt').read_text())]
target, frame = rows[:2]
sources, moves = rows[2:17], rows[17:25]
pos, col = rows[25:27]
head = rows[27:32]
lean_encoded_source, lean_decoded_target = rows[32:34]
assert len(head) == 5 and all(len(x) == 60 for x in rows)
def apply(s, p):
    return bytes(s[i] for i in p)
def compose(p, q):
    return bytes(p[i] for i in q)
identity = bytes(range(60))
# Track colored centers only. Every physical B move preserves this site set.
sites = tuple(range(36,60))
proj = [bytes(sites.index(m[i]) for i in sites) for m in moves]
# Encode is act(selector, run(s, back(headWord))). Undo by composing
# inverse physical head pullbacks. The export lists the inverse moves
# explicitly below, so the operation is independent of move numbering.
# Each head row is a forward move pullback. Recover inverse permutations.
invhead = [bytes(p.index(i) for i in range(60)) for p in reversed(head)]
def encode(s):
    for p in invhead:
        s = apply(s,p)
    return bytes(col[s[pos[i]]] for i in range(60))
# All encoded centers read only corners/centers, never edges.
pull = identity
for p in invhead:
    pull = compose(pull,p)
center_pull = [pull[pos[i]] for i in range(36,60)]
assert all(i in sites for i in center_pull)
# Cross-check the entire encoding against Lean and the reverse on this target.
assert encode(sources[1]) == lean_encoded_source
assert encode(lean_decoded_target) == target
assert all(col[sources[1][k]] == lean_encoded_source[i]
           for i,k in zip(range(36,60),center_pull))
counts = []
orbit_sizes = []
for s in sources:
    start = bytes(s[i] for i in sites)
    seen = {start}
    todo = deque([start])
    while todo:
        p = todo.popleft()
        for m in proj:
            q = apply(p,m)
            if q not in seen:
                seen.add(q)
                todo.append(q)
        assert len(seen) <= 933120
    orbit_sizes.append(len(seen))
    assert 933120 % len(seen) == 0
    matches = sum(all(col[p[sites.index(k)]] == target[i]
                      for i,k in zip(range(36,60),center_pull)) for p in seen)
    counts.append(matches * (933120 // len(seen)))
    # A known-positive control uses the same source with the empty B word.
    if s == sources[1]:
        control_matches = sum(all(col[p[sites.index(k)]] == lean_encoded_source[i]
            for i,k in zip(range(36,60),center_pull)) for p in seen)
        assert control_matches == 1
# The full B orbit is transitive, and projection to centers is equivariant.
# A move carrying one center pattern to another bijects their full fibers.
# Thus each projected pattern has 933120 / orbit_size full states. The
# ProjectedPalette injectivity and disjointness theorems separate sources.
b03_centers = [bytes(map(int, line.split(','))) for line in
               (here / 'fiber12-b03-centers.txt').read_text().splitlines()]
assert len(b03_centers) == 576 and all(len(c) == 24 for c in b03_centers)
b03_matches = sum(c == target[36:] for c in b03_centers)
assert b03_matches == 0
result = {
    'target': 'run (B03SupplyOutside.chosenTarget 16) [2,6,10]',
    'slice': 12,
    'fiber': 'literal centers of target, all legal edges and corners',
    'fiber_size': 239500800 * 11520,
    'b03_symmetry_center_matches': b03_matches,
    'center_orbit_sizes': orbit_sizes,
    'matching_full_states_by_source': counts,
    'matching_full_states': sum(counts),
    'outside_pinned_bank': 239500800 * 11520 - sum(counts),
    'budget': '5 head + at most 5 source + at most 11 B = 21',
    'scope': 'pinned 15-source ProjectedPalette only; other routes unrestricted',
}
print(json.dumps(result, indent=2))
