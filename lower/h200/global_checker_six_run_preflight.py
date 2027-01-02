"""Bound the cost of a six-run target-first join before expanding it."""
from bisect import bisect_right
from collections import defaultdict,Counter
from hashlib import sha256
from time import monotonic
import json
from global_checker_guard_slice_seeds import ROOT
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import rotations,step

ED=tuple(range(24,36))

def triple_index(left,right):
    l=[proj(p,ED) for p in left.trit]
    r=[proj(p,ED) for p in right.trit]
    dl=[min(left.depth[81*c+i] for c in range(11520)) for i in range(81)]
    dr=[min(right.depth[81*c+i] for c in range(11520)) for i in range(81)]
    index=defaultdict(list)
    prefixes=[]
    for i,p in enumerate(l):
      for j,q in enumerate(r):
        pq=mul(p,q)
        for k,s in enumerate(l):
            key=mul(pq,s); cost=dl[i]+dr[j]+dl[k]
            index[key].append((cost,(i,j,k)))
            prefixes.append((inv(key),cost,(i,j,k)))
    prices={}
    for key,rows in index.items():
        rows.sort()
        prices[key]=[v[0] for v in rows]
    return index,prices,prefixes

def count(target,first,second):
    _,_,prefixes=first
    suffix,prices,_=second
    hist=Counter()
    left_keys=set()
    right_keys=set()
    example=None
    for rr,rot in enumerate(rotations):
        y=step(target,inv(rot))
        edge=bytes(v-24 for v in y[24:36])
        for pi,cost,ijk in prefixes:
            key=mul(pi,edge)
            if key not in suffix:continue
            for d,n in Counter(prices[key]).items():
                hist[cost+d]+=n
            for d,lmn in suffix[key]:
                if cost+d<=23:
                    i,j,k=ijk
                    l,m,n=lmn
                    left_keys.add((rr,j,l,n))
                    right_keys.add((rr,i,k,m))
            cand=(cost+suffix[key][0][0],rr,ijk+suffix[key][0][1])
            if example is None or cand<example:example=cand
    return hist,example,len(left_keys),len(right_keys)

def main():
    start=monotonic()
    a,b=End(A),End(B)
    first=triple_index(a,b)
    second=triple_index(b,a)
    setup=monotonic()-start
    source=ROOT/'center-fibers-audit/four-run-body-panel-manifest.json'
    selected=[r for r in json.loads(source.read_text())['bodies']
              if r['slice'] in (6,23) and r['sample']==1]
    out=[]
    for row in selected:
        target=bytes(24)+bytes.fromhex(row['body'])
        orders=[]
        for side,(x,y) in enumerate(((first,second),(second,first))):
            hist,example,lk,rk=count(target,x,y)
            n21=sum(v for d,v in hist.items() if d<=21)
            n23=sum(v for d,v in hist.items() if d<=23)
            orders.append(dict(start_side=side,edge_tuples=sum(hist.values()),
                price_lower_pass21=n21,price_lower_pass23=n23,
                naive_center_scan_entries23=2*11520*n23,
                distinct_triple_projection_keys23=[lk,rk],
                cached_initial_scan_entries23=11520*(lk+rk),
                cheapest_edge_tuple=example))
        out.append(dict(slice=row['slice'],sample=row['sample'],orders=orders))
    return dict(input_sha256=sha256(source.read_bytes()).hexdigest(),bodies=out,
                setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
                scope='Exact edge tuple counts by minimum trit-conditioned run '
                      'prices, including all frames. Center and corner constraints '
                      'are not applied. Scan estimate is for independently '
                      'recovering two triple-core center lists per tuple.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
