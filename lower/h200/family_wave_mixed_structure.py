"""Exact edge-only obstruction for A-only extensions of a fixed edge."""
from itertools import product
from model import identity, moves, step

A=(0,1,2,5,8,9,10,13)
B=(3,4,6,7)
def play(x,path):
    for m in path:x=step(x,moves[m])
    return x
tails=[tuple(m for f,n in zip(B,trits) for m in [f]*n)
       for trits in product(range(3),repeat=4)]
# Distinct labels make equality independent of the initial edge assignment.
for depth in range(5):
    groups={}
    paths=[p for n in range(depth+1) for p in product(A,repeat=n)]
    for p in paths:
        x=play(identity,p)
        e=x[24:36]
        orbit=min(play(x,q)[24:36] for q in tails)
        groups.setdefault(orbit,set()).add(e)
    print('depth',depth,'paths',len(paths),'edge_orbits',len(groups),
          'orbits_with_multiple_edges',sum(len(v)>1 for v in groups.values()),
          'max_edges_per_orbit',max(map(len,groups.values())),flush=True)
