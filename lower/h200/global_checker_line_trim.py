"""Remove forced missing trits from the AA/BB-swapped AB hull moment bound."""
from global_checker_cross import audit,ROOT,histogram,A,G,HIST,TOTAL
from itertools import accumulate
from math import isqrt
from time import perf_counter
import json
assert __debug__
start=perf_counter()
ref=audit()
assert ref==json.loads((ROOT/'global-checker-cross.json').read_text())
prior=ref['levels'][-1]
rows=[list(map(int,l.split()[1:])) for l in (ROOT/'global-checker-cross.txt').read_text().splitlines() if l.startswith('moment ')]
assert [x[0] for x in rows]==list(range(9))
g2=rows[-1][2]
ball=list(accumulate(HIST))
scale=10000
left=histogram(A)
out=[];saved=0;prev=0
for d in range(6,9):
    # Discarded trits are those with unaffordable final balls under the
    # original selection. Never count deletion of the same term twice.
    lost=[sum(n for i,n in enumerate(row) if 10*ball[min(11,23-d-i)]<=ball[-1]) for row in left]
    roots=sum(isqrt(n*scale**2) for n in lost)
    delta=roots**2-prev
    assert delta>0
    prev=roots**2
    inner=g2-isqrt(g2*rows[d-1][2])
    saved+=delta*inner
    out.append(dict(depth=d,roots=roots,delta=delta,inner=inner,discarded=sum(lost)))
# Moment is stored as G times the sum of weighted squared densities.
# Use floor to allow rational D if denominators have not been certified.
saving=81*G*saved//(369600*scale**2)
moment=prior['second_moment_numerator']-saving
net=prior['net_at_least']
bound=-((4*moment-G*net)//(5*G))
gain=json.loads((ROOT/'global-checker-line-cross-gain.json').read_text())
assert gain['prior']==prior['union_at_least']<bound<=TOTAL
print(json.dumps(dict(scale=scale,steps=out,old=prior['union_at_least'],saving_GD=saving,
    moment=moment,net=net,bound=bound,improvement=bound-prior['union_at_least'],
    plus_nonfree=bound+gain['gain'],percent=100*(bound+gain['gain'])/TOTAL,
    seconds=perf_counter()-start),indent=2))
