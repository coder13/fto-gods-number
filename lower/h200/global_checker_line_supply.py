"""Capacity of a family of target-to-source prefixes shared across palettes."""
import sys,json
from hashlib import sha256
from pathlib import Path
from global_checker_target_schedule import EDGE_SHA256
from collections import Counter
from time import perf_counter

start=perf_counter()
index,trace=map(Path,sys.argv[1:])
assert __debug__ and sha256(index.read_bytes()).hexdigest()==EDGE_SHA256
digest='e766ee04586fafb941eb084c3bbf158380655b41136f767d7c5aa66dbb8952b5'
assert sha256(trace.read_bytes()).hexdigest()==digest
def normal(d):
    a,b=1,16
    total=1
    for i in range(d):
        total+=b
        a,b=b,208 if i==0 else 12*(a+b)
    # length two has 208, subsequent terms follow the opposite-block recurrence
    return total
def ceil(a,b):return (a+b-1)//b
N=11520*369600
F=N*369600
E=239500800
total=[0]*5
top=Counter();splits=Counter()
with index.open() as edges,trace.open() as counts:
    for i,(r,t) in enumerate(zip(edges,counts,strict=True)):
        edge,stab=r.split()
        idx,*nums=map(int,t.split())
        assert idx==i and len(nums)==5 and min(nums)>=0
        mass=576//int(stab)
        for j,n in enumerate(nums):total[j]+=mass*n
        k=sum(nums)
        top[k]+=mass
        splits[int(stab)]=max(splits[int(stab)],k)

assert i+1==416888 and sum(top.values())==E
for d in range(9,14):assert sum(total[:d-8])==12*normal(d)
# One sequence maps every fixed raw edge to a single raw source edge.
# Across all target edges it permutes edges. Charge the largest supplies first.
left=F*E
used=0
for k in sorted(top,reverse=True):
    take=min(top[k]*normal(10),ceil(left,k))
    left-=take*k
    used+=take
    if left<=0:break
assert left<=0
excess=sum((s-k)*m for s,m in top.items() if s>k)
assert used==ceil(F*E-normal(10)*excess,k)
def bound(k):return dict(routes=k,line=ceil(N,k),edge=ceil(F,k))
print(json.dumps(dict(trace=digest,index=EDGE_SHA256,normal13=normal(13),normal10=normal(10),
    total=total,any_source=bound(max(top)),free_source=bound(splits[1]),
    by_stabilizer=dict(sorted(splits.items())),all_edges_prefix_instances=used,
    cutoff=k,excess=excess,average_floor=used//E,identical_prefix_schedule=ceil(F*E,sum(total)),
    seconds=perf_counter()-start),indent=2))
