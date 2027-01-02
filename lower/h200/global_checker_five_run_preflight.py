"""Price-aware center projection preflight for two fixed five-run bodies.

Counts upper bounds on full factorizations. No corner words are claimed.
"""
from collections import Counter,defaultdict
from time import monotonic
from hashlib import sha256
import json
from global_checker_adaptive_stripe import Orbits,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import moves,rotations,solved,step

ED=tuple(range(24,36))

def edge_index(left,right):
    l=[proj(p,ED) for p in left.trit]
    r=[proj(p,ED) for p in right.trit]
    lr=[[mul(p,q) for q in r] for p in l]
    triples=defaultdict(list)
    for i in range(81):
      for j in range(81):
       for k in range(81):
        triples[mul(lr[i][j],l[k])].append((i,j,k))
    return triples,[(inv(mul(p,q)),j,k) for j,p in enumerate(r) for k,q in enumerate(l)]

def tuples(target,index):
    triples,pairs=index
    for rr,r in enumerate(rotations):
        y=step(target,inv(r))
        e=bytes(v-24 for v in y[24:36])
        for pair_inv,l,m in pairs:
            for i,j,k in triples.get(mul(e,pair_inv),()):
                yield rr,y,(i,j,k,l,m)

def projection_bound(target,left,right,side,index,orbits,budgets):
    rs,ls=S[side],S[1-side]
    hl=orbits[side]
    lc=[proj(p,rs) for p in left.core]
    rc=[proj(p,ls) for p in right.core]
    lt=[proj(p,ls) for p in left.trit]
    rt=[proj(p,rs) for p in right.trit]
    lci=[inv(p) for p in lc]
    rci=[inv(p) for p in rc]
    colors=sorted({solved[h] for h in rs})
    rs0=bytes(colors.index(solved[h]) for h in rs)
    ls0=bytes(solved[h] for h in ls)
    # The R side has two cores. The palette after the first trit has
    # an injective core orbit in these orders, checked here.
    pair_src={}
    min_l=[min(left.depth[81*c+t] for c in range(11520)) for t in range(81)]
    min_r=[min(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    totals=Counter()
    maxrow=Counter()
    for rr,y,(i,j,k,l,m) in tuples(target,index):
        totals['edge_tuples']+=1
        low=min_l[i]+min_r[j]+min_l[k]+min_r[l]+min_l[m]
        if low>max(budgets):continue
        totals['edge_price_pass']+=1
        if i not in pair_src:
            start=action(ls0,lt[i])
            src={action(start,p):d for d,p in enumerate(rc)}
            assert len(src)==11520
            pair_src[i]=src
        src=pair_src[i]
        pair_cost=Counter()
        yl=action(bytes(y[h] for h in ls),inv(lt[m]))
        for f,p in enumerate(rci):
            d=src.get(action(action(yl,p),inv(lt[k])))
            if d is not None:
                pair_cost[right.depth[81*d+j]+right.depth[81*f+l]]+=1
        if not pair_cost:continue
        totals['both_edge_and_pair']+=1
        # H Q H Q' H. For each first and last core, an intermediate
        # core exists exactly when the intervening palettes share an orbit.
        # Its multiplicity is the stabilizer size in H. Its price is
        # bounded below by the cheapest left run at trit k.
        pre=Counter()
        for c,p in enumerate(lc):
            z=action(action(rs0,p),rt[j])
            oid=hl.which[z]
            pre[oid,left.depth[81*c+i]]+=1
        post=Counter()
        yr=bytes(colors.index(y[h]) for h in rs)
        for g,p in enumerate(lci):
            z=action(action(yr,p),inv(rt[l]))
            oid=hl.which[z]
            post[oid,left.depth[81*g+m]]+=1
        triple_lower=Counter()
        by_orbit=defaultdict(list)
        for (oid,cost),n in post.items():by_orbit[oid].append((cost,n))
        for (oid,cost),n in pre.items():
            stab=11520//len(hl.rows[oid])
            assert stab*len(hl.rows[oid])==11520
            for gc,ng in by_orbit.get(oid,()):
                triple_lower[cost+gc+min_l[k]]+=n*ng*stab
        for budget in budgets:
            n=sum(nt*np for tc,nt in triple_lower.items()
                  for pc,np in pair_cost.items() if tc+pc<=budget)
            totals['representation_upper_'+str(budget)]+=n
            maxrow[str(budget)]=max(maxrow[str(budget)],n)
    return dict(totals),dict(maxrow)

def main():
    start=monotonic()
    a,b=End(A),End(B)
    source=ROOT/'center-fibers-audit/four-run-body-panel-manifest.json'
    data=json.loads(source.read_text())
    selected=[r for r in data['bodies'] if r['slice'] in (6,23) and r['sample']==1]
    assert len(selected)==2
    orbit=[]
    for side,end in enumerate((a,b)):
        sites=S[side]
        assert all(proj(p,sites)==bytes(range(12)) for p in end.trit)
        orbit.append(Orbits([proj(moves[m],sites) for m in end.moves[::2]]))
    setup=monotonic()-start
    results=[dict(slice=r['slice'],sample=r['sample'],side=r['side'],orders=[])
             for r in selected]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        index=edge_index(left,right)
        for r,out in zip(selected,results):
            target=bytes(24)+bytes.fromhex(r['body'])
            stats,maxrow=projection_bound(target,left,right,side,index,orbit,(21,23))
            out['orders'].append(dict(start_side=side,counts=stats,max_tuple=maxrow))
        del index
    return dict(input_sha256=sha256(source.read_bytes()).hexdigest(),
        setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        bodies=results,scope='Center-and-edge priced upper for five-run '
        'representations, using minimum price for the middle of three '
        'same-side cores. Corners ignored; no full-state witness claimed.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
