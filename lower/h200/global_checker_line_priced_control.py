"""Physical AA key controls with independently varied alignments and trits."""
from global_checker_route import End,A,B,B_SITES
from model import play,identity,solved,rotations,undo
from extend23 import check,inverse
from random import Random
from operator import itemgetter
from time import perf_counter
import json
start=perf_counter()
assert __debug__
h=End(A)
rng=Random(17607)
def mul(a,b):return b.translate(a+bytes(196))
X=itemgetter(*(j for j in range(36,60) if j not in B_SITES))
Y=itemgetter(*B_SITES)
def key(x):
    return X(x),Y(mul(x,inverse(h.core[h.visible[x[:24]]])))
assert all(X(mul(solved,t))==X(solved) and Y(t)==Y(identity) for t in h.trit)
assert all(X(t)==X(identity) for t in h.core)
edges=lambda x:x[24:36]
tindex={edges(t):t for t in h.trit}
assert len(tindex)==81
def sample(n):return rng.randrange(n)
positive=0
attempts=0
for _ in range(128):
    w=[sample(16) for _ in range(7+sample(2))]
    u=play(identity,w)
    r=rotations[sample(12)]
    z=h.trit[sample(81)]
    m=mul(u,inverse(mul(z,r)))
    c=sample(11520)
    reference=key(mul(mul(solved,h.core[c]),m))
    assert reference[0]==X(mul(solved,m))
    for a in range(81):
        j=sample(933120)
        first=h.path(c*81+a)
        last=h.path(j)
        x=play(solved,first+w+last)
        before=mul(h.trit[a],m)
        y=mul(x,inverse(r))
        e=edges(before)
        off=bytes(24+e.index(k) for k in edges(y))
        assert key(mul(y,inverse(tindex[off])))==reference
        if len(first+w+last)<=23:
            assert check(x,undo(first+w+last))==solved
            positive+=1
        attempts+=1
assert positive
print(json.dumps(dict(attempts=attempts,dual=positive,seconds=perf_counter()-start),indent=2))
