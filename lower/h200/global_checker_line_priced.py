"""Price the existing same-side, free-alignment key census at total cost 23."""
from global_checker_cells import histogram,HIST,TOTAL,ROOT
from itertools import accumulate
from collections import Counter
from hashlib import sha256
from time import perf_counter
import json
assert __debug__
start=perf_counter()
cum=list(accumulate(HIST))
left=histogram((0,1,2,5))
def price(weights,n,k):
    assert 0<k<=11520*n
    t=weights[(k-1)//n]
    deficit=sum(max(0,t-v) for v in weights)
    q,r=divmod(k,n)
    paid=k*t-n*deficit
    assert paid==n*sum(weights[:q])+r*t
    return dict(threshold=t,deficit=deficit,paid=paid)
rows=[]
prior=0
for d in [7,8]:
    file=ROOT/f'global-checker-same{d}.txt'
    line,=[l for l in file.read_text().splitlines() if l.startswith('scan ')]
    depth,m,n,total=map(int,line.split()[1:])
    assert depth==d and m>=n and n*11520>=total>prior
    k=total-prior
    weights=sorted(sum(a*cum[min(11,23-d-i)] for i,a in enumerate(h)) for h in left)
    rows.append(dict(depth=d,sha256=sha256(file.read_bytes()).hexdigest(),middles=m,
        templates=n,keys=total,selected=k,raw=price(weights,m,k),distinct=price(weights,n,k)))
    prior=total
floor=sum(r['distinct']['paid'] for r in rows)
print(json.dumps(dict(rows=rows,rotation_lower=floor,rotation_population=TOTAL,
    percentage=100*floor/TOTAL,uncredited_max=TOTAL-floor,seconds=perf_counter()-start),indent=2))
