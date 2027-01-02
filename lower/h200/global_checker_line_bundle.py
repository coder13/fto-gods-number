"""Use free even-colour bundles for the opposite-side selective census."""
from global_checker_route import A,B,End,B_SITES
from global_checker_cells import HIST,ROOT,read,TOTAL
from model import identity,solved,play,moves
from operator import itemgetter
from time import perf_counter
from itertools import accumulate
from collections import Counter
import json
assert __debug__
start=perf_counter()
h=End(A)
Y=itemgetter(*B_SITES)
X=itemgetter(*(j for j in range(36,60) if j not in B_SITES))
def mul(a,b):return b.translate(a+bytes(196))
palette=Y(solved)
def rename(g):
    pairs=set(zip(palette,Y(mul(solved,g))))
    return dict(pairs) if len(pairs)==4 else None
C=[g for g in h.core if rename(g)]
assert len(C)==12 and len({tuple(sorted(rename(g).items())) for g in C})==12
assert all(mul(a,b) in C for a in C for b in C)
parts=set()
for c in h.core:
    parts.add(tuple(sorted(h.corner[mul(g,c)[:24]] for g in C)))
assert len(parts)==960 and sorted(i for p in parts for i in p)==list(range(11520))
ball=list(accumulate(HIST))
def price(n,k,d,net):
    assert k%12==0 and k<=n*11520
    weight=[ball[min(11,23-d-i)] for i in range(12)]
    if net:weight=[max(0,10*b-ball[-1]) for b in weight]
    costs=[weight[i] for i in h.depth]
    per=[sum(costs[j:j+81]) for j in range(0,len(costs),81)]
    vals=sorted(sum(per[i] for i in p) for p in parts)
    kth=k//12
    t=vals[(kth-1)//n] if kth else 0
    deficit=sum(max(0,t-w) for w in vals)
    amount=kth*t-n*deficit
    if n:
        q,r=divmod(kth,n)
        assert amount==n*sum(vals[:q])+r*t
    return [n,kth,t,deficit,amount,len(set(per)),len(set(vals))]
rows=read(ROOT/'global-checker-eight.txt')[1]
normal=[price(m,k,d,False) for d,m,k,*_ in rows]
net=[price(m,k,d,True) for d,m,k,*_ in rows]
from extend23 import inverse
from random import Random
rng=Random(3107)
def key(u,c):
    s=mul(mul(solved,c),u)
    z=h.core[h.visible[s[:24]]]
    # B core has the same corner permutation but acts on A sites.
    z=finish.core[finish.corner[z[:24]]]
    return bytes(X(mul(s,inverse(z)))),bytes(Y(s))
finish=End(B)
def transport(k,g):
    x,y=k
    a=bytearray(solved)
    a[36:45],a[51:54]=x[:9],x[9:]
    lift=finish.core[finish.corner[g[:24]]]
    rho=rename(g)
    return bytes(X(mul(bytes(a),inverse(lift)))),bytes(rho[t] for t in y)
checks=0
for _ in range(128):
    u=play(identity,[rng.randrange(16) for _ in range(8)])
    c=rng.choice(h.core)
    k=key(u,c)
    images=[transport(k,g) for g in C]
    assert len(set(images))==12 and images==[key(u,mul(g,c)) for g in C]
    checks+=len(images)
# Force aliasing through a left core change to the middle.
s=rng.choice(h.core)
u=play(identity,[3,6,0,9])
v=mul(s,u)
for i in range(11520):
    c=h.core[i]
    assert key(u,c)==key(v,mul(c,inverse(s)))
prior=json.loads((ROOT/'global-checker-line-trim.json').read_text())
moment=prior['moment']
net_total=sum(r[4] for r in net)
bound=-((4*moment-11520*net_total)//57600)
nonfree=prior['plus_nonfree']-prior['bound']
assert bound>prior['bound'] and net_total>prior['net']
print(json.dumps(dict(normal=normal,selective=net,controls=checks,aliases=11520,
  single=sum(r[4] for r in normal),net=net_total,moment=moment,union=bound,
  gain=bound-prior['bound'],plus_nonfree=bound+nonfree,percent=(bound+nonfree)*100/TOTAL,
  seconds=perf_counter()-start),indent=2))
