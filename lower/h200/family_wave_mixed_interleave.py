"""Test minimal interleaving for mixed-edge entry generation."""
from itertools import product
from model import identity,moves,step
A=(0,1,2,5,8,9,10,13)
B=(3,4,6,7,11,12,14,15)
def play(x,path):
    for m in path:x=step(x,moves[m])
    return x
tails=[tuple(m for f,n in zip(B[:4],t) for m in [f]*n)
       for t in product(range(3),repeat=4)]
for name,paths in [
    ('A2',list(product(A,repeat=2))),
    ('BA',list(product(B,A))),
    ('A2_BA',list(product(A,repeat=2))+list(product(B,A)))]:
    groups={}
    for p in paths:
        x=play(identity,p)
        key=min(play(x,t)[24:36] for t in tails)
        groups.setdefault(key,set()).add(x[24:36])
    print(name,'paths',len(paths),'orbits',len(groups),
          'mixed',sum(len(v)>1 for v in groups.values()),
          'max_edges',max(map(len,groups.values())))
