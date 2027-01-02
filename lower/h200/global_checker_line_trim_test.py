"""Exact small-sector tests with collisions and independently permuted price columns."""
from math import isqrt
from random import Random
from fractions import Fraction
rng=Random(24569)
assert __debug__
scale=10000
strict=0
for trial in range(1000):
    # Rows are keys inside one sector group. Duplicate keys across middles
    # count once in actual occupancy but with multiplicity in the bound.
    g=rng.randint(2,10)
    widths=[rng.randint(1,7) for _ in range(rng.randint(2,7))]
    sites=[(j,i) for j,n in enumerate(widths) for i in range(n)]
    g=min(g,len(sites))
    trits=rng.randint(1,9)
    m=rng.randint(1,8)
    rows=[rng.sample(sites,g) for _ in range(m)]
    profiles=[[rng.randint(0,trits) for _ in range(g)]]
    for _ in range(2):
        profiles.append([rng.randint(n,trits) for n in profiles[-1]])
    depths=[rng.randrange(3) for _ in range(m)]
    loss=[]
    for d in depths:
        loss.append([set(rng.sample(range(trits),r)) for r in rng.sample(profiles[d],g)])
    before=Fraction(0);after=Fraction(0)
    for j,n in enumerate(widths):
        before+=Fraction(m*trits*sum(sum(y==j for y,i in row)**2 for row in rows),n)
        for a in range(trits):
            kept={key for row,discard in zip(rows,loss) for key,miss in zip(row,discard)
                  if key[0]==j and a not in miss}
            after+=Fraction(len(kept)**2,n)
    roots=[sum(isqrt(r*scale**2) for r in p)**2 for p in profiles]
    saving=Fraction(m*sum(roots[d] for d in depths),sum(widths)*scale**2)
    assert before>=after+saving
    strict+=saving>0
print('1000 exact trials, positive deductions',strict)
