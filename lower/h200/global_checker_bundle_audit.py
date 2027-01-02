"""Independent quantile audit of the twelve-key pricing certificate."""
from collections import Counter
from pathlib import Path
from itertools import accumulate
import json
from global_checker_cells import HIST, read

assert __debug__
root=Path('results')
report=json.loads((root/'global-checker-line-bundle.json').read_text())
_,levels=read(root/'global-checker-eight.txt')
ball=list(accumulate(HIST))
for net,name in [(False,'normal'),(True,'selective')]:
    for (d,n,k,*_),row in zip(levels,report[name],strict=True):
        assert k%12==0
        # Check certificate arithmetic before reconstructing prices below.
        n0,q,t,deficit,paid,*_=row
        assert (n0,q)==(n,k//12)
        assert paid==q*t-n*deficit
        assert paid>=0
        if n==0: assert q==paid==0
        else: assert 0<=q<=960*n
    assert sum(r[4] for r in report[name])==report['net' if net else 'single']
assert report['union']==-((4*report['moment']-11520*report['net'])//57600)
assert report['plus_nonfree']-report['union']==697711362600
print('18 threshold certificates and combined arithmetic agree')

# Reconstruct the price distribution from the physical corner action,
# independently of the sorting and threshold code in the producer.
from global_checker_route import End, A, B_SITES
from model import solved
h=End(A)
def mul(a,b):return b.translate(a+bytes(196))
def palette(s):return tuple(s[j] for j in B_SITES)
s=palette(solved)
sub=[i for i,g in enumerate(h.core) if len(set(zip(s,palette(mul(solved,g)))))==4]
assert len(sub)==12
seen=set()
orbits=[]
for i,c in enumerate(h.core):
    if i in seen:continue
    orbit={h.corner[mul(h.core[g],c)[:24]] for g in sub}
    assert len(orbit)==12 and not (seen & orbit)
    seen.update(orbit)
    orbits.append(orbit)
assert len(seen)==11520
for net,name in [(False,'normal'),(True,'selective')]:
    for (d,n,k,*_),row in zip(levels,report[name],strict=True):
        _,q,t,deficit,paid,*_=row
        weights=[ball[min(11,23-d-i)] for i in range(12)]
        if net:weights=[max(0,10*x-ball[-1]) for x in weights]
        costs=[weights[x] for x in h.depth]
        per=[sum(costs[i*81:(i+1)*81]) for i in range(11520)]
        hist=Counter(sum(per[i] for i in orbit) for orbit in orbits)
        assert sum(hist.values())==960
        assert deficit==sum(count*max(0,t-w) for w,count in hist.items())
        assert sum(count*n for w,count in hist.items() if w<t)<=q
        if q:
            assert q<=sum(count*n for w,count in hist.items() if w<=t)
        remaining=q
        actual=0
        for w,count in sorted(hist.items()):
            take=min(remaining,count*n)
            actual+=take*w
            remaining-=take
        assert remaining==0 and actual==paid
print('18 physical orbit-price distributions independently reconstructed')
