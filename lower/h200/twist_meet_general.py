"""Heuristic search for V J (p inverse(V) inverse(p)).

For frame f, Z = f p acts as a colour permutation c. Require
solved V J p D = c solved V, joined by conjugacy on corners and edges.
Search sampled short pivot blocks J after cycle-type filtering.
"""
from twist_meet import D,execute
from model import (moves,group_actions,solved,identity,step,frames,rotations,
                   require,play)
from prefix23 import words
from model import stabilizer
from collections import defaultdict
from functools import cache
P=[p for p,c in stabilizer('-')[0]]
@cache
def inverse(p):return bytes(p.index(i) for i in range(60))
@cache
def rename(p):return tuple(moves.index(step(p,step(m,inverse(p)))) for m in moves)
def sig(p):
    def cycles(items):
        a=set(items); s=[]
        while a:
            i=next(iter(a));n=0
            while i in a:
                a.remove(i);i=p[i];n+=1
            s.append(n)
        return tuple(sorted(s))
    return cycles(range(24)),cycles(range(24,36))
Z=defaultdict(list)
for p,c in group_actions():
    z=step(rotations[frames.index(step(c,step(solved,p)))],inverse(p))
    require(step(solved,z)==step(c,solved),'Z')
    Z[p,sig(z)].append((z,c))
def possible(d):
    for w in words(d):
        maps=[p for p in P if tuple(rename(p)[m] for m in w)==w]
        if any(tuple(rename(p)[m] for m in w)<w for p in P):continue
        for p in P:
            if any(step(t,step(p,inverse(t)))<p for t in maps):continue
            q=step(play(identity,w),step(p,D))
            if (p,sig(q)) in Z:yield w,p,q,Z[p,sig(q)]

def search(ds):
    jobs=[]
    for d in ds:
        require(0<=d<=4,'pivot length')
        for w,p,q,options in possible(d):
            if d<2 and step(p,p)==identity: continue
            if d>=4 and len(options)>3: continue
            stab=[t for t in P if step(t,p)==step(p,t) and tuple(rename(t)[m] for m in w)==w]
            first=sum(1<<m for m in range(16) if min(rename(t)[m] for t in stab)==m)
            jobs.append((q,rename(p),(23-d)//2-5,first,w,options))
    execute(jobs)


if __name__=='__main__':
    import sys
    search(list(map(int,sys.argv[1:])) or range(5))
