"""Reduce openings for bodies with several first-turn orbits.

Choose a shortest solution over all corners in a stabilizer orbit, then
minimize first move numerically and remaining moves in face-first order.
The suffix must obey normal adjacency. A prefix transformed under any
stabilizer cannot have an earlier equivalent, even allowing unrestricted
words and even if a replacement changes adjacency at the cut.
"""
from functools import lru_cache
from itertools import product
from model import identity,stabilizer,step,require,moves
from prefix23 import words,order

# Compose the native move permutations from right to left, keeping
# the distinct site labels. The independent sticker audit uses the
# opposite evaluation order on its own geometry.
_NATIVE=tuple(m+bytes(196) for m in moves)

def effect(word):
    row=identity
    for m in reversed(word):
        row=row.translate(_NATIVE[m])
    return row

def key(w):
    return len(w),w[:1],order(w[1:])

@lru_cache(None)
def select(sites,first):
    best={identity:()}
    for m in first:
        for k in range(4):
            for tail in product(range(16),repeat=k):
                w=(m,)+tail
                x=effect(w)
                if x not in best or key(w)<key(best[x]):
                    best[x]=w
    reps={}
    for p in sites:
        inv=bytes(p.index(i) for i in identity)
        for m in first:
            t=moves.index(step(inv,step(moves[m],p)))
            if t in first: reps.setdefault(m,[]).append((p,inv))
    paths=[(m,)+w for m in first for w in words(3)]
    index={w:i for i,w in enumerate(paths)}
    keep={0}
    for x,w in best.items():
        if len(w)<4: continue
        require(w in index,'least suffix is not normal')
        for p,inv in reps[w[0]]:
            y=step(inv,step(x,p))
            if key(best[y])<key(w): break
        else: keep.add(index[w])
    return tuple(sorted(keep))

def openings(base):
    group,first=stabilizer(base)
    return select(tuple(sorted(p for p,c in group)),first)
