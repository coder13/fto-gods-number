"""Exact charged six-run join for one predeclared edge tuple per body/order.

The selected tuples are the cheapest edge-price lower bounds in the
preflight. This is a partial control, not six-run membership in full.
"""
from collections import Counter,defaultdict
from bisect import bisect_right
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_adaptive_stripe import action
from global_checker_five_run_join import Transport
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from extend23 import check,rename
from model import solved,step,play,undo,rotations

def triples(start,goal,q1,q2,q3,trits,end,tr,limit):
    """All core triples in start C q1 C q2 C q3 = goal, priced."""
    ti,tj,tk=trits
    minmid=min(end.depth[81*c+tj] for c in range(11520))
    out=defaultdict(list)
    for g,p in enumerate(tr.core):
        cost=end.depth[81*g+tk]
        z=action(action(action(goal,inv(q3)),inv(p)),inv(q2))
        oid,tw=tr.which[z]
        out[oid].append((cost,g,tw))
    for oid in out:out[oid].sort()
    prices={oid:[x[0] for x in row] for oid,row in out.items()}
    found=[]
    for c,p in enumerate(tr.core):
        cc=end.depth[81*c+ti]
        nlimit=limit-cc-minmid
        if nlimit<0:continue
        z=action(action(start,p),q1)
        oid,tz=tr.which[z]
        if oid not in out:continue
        n=bisect_right(prices[oid],nlimit)
        for gc,g,tw in out[oid][:n]:
            for h in tr.stab[oid]:
                e=tr.index[mul(mul(inv(tz),h),tw)]
                cost=cc+end.depth[81*e+tj]+gc
                if cost<=limit:found.append((cost,c,e,g))
    return sorted(found)

def join_tuple(body,side,frame,trits,left,right,transports,corner_ids,budget=23,minima=None):
    i,j,k,l,m,n=trits
    rs,ls=S[side],S[1-side]
    y=step(body,inv(rotations[frame]))
    colors=[sorted({solved[h] for h in sites}) for sites in (rs,ls)]
    encode=lambda vals,cols:bytes(cols.index(v) for v in vals)
    rs0=encode((solved[h] for h in rs),colors[0])
    rsy=encode((y[h] for h in rs),colors[0])
    ls0=encode((solved[h] for h in ls),colors[1])
    lsy=encode((y[h] for h in ls),colors[1])
    lt=[proj(p,ls) for p in left.trit]
    rt=[proj(p,rs) for p in right.trit]
    if minima is None:
        ml=[min(left.depth[81*c+t] for c in range(11520)) for t in (i,k,m)]
        mr=[min(right.depth[81*c+t] for c in range(11520)) for t in (j,l,n)]
    else:
        lm,rm=minima
        ml=[lm[t] for t in (i,k,m)]
        mr=[rm[t] for t in (j,l,n)]
    unit=bytes(range(12))
    lefts=triples(rs0,rsy,rt[j],rt[l],rt[n],(i,k,m),left,
                  transports[side],budget-sum(mr))
    rights=triples(action(ls0,lt[i]),lsy,lt[k],lt[m],unit,(j,l,n),right,
                   transports[1-side],budget-sum(ml))
    # Restrict the Cartesian product by total price before forming corners.
    rprices=[r[0] for r in rights]
    count=sum(bisect_right(rprices,budget-l[0]) for l in lefts)
    if count>1000000:
        return {},dict(left_triples=len(lefts),right_triples=len(rights),
                       priced_products=count,stopped=True)
    lc=[p[:24] for p in left.core]
    rc=[p[:24] for p in right.core]
    best={}
    for cost,c,e,g in lefts:
        upto=bisect_right(rprices,budget-cost)
        for pc,d,f,h in rights[:upto]:
            cp=lc[c]
            for factor in (rc[d],lc[e],rc[f],lc[g],rc[h],rotations[frame][:24]):
                cp=mul(cp,factor)
            ix=corner_ids[action(solved[:24],cp)]
            if ix not in best or cost+pc<best[ix][0]:
                best[ix]=(cost+pc,(c,i,d,j,e,k,f,l,g,m,h,n,frame))
    return best,dict(left_triples=len(lefts),right_triples=len(rights),
                     priced_products=count,stopped=False)

def main():
    start=monotonic()
    a,b=End(A),End(B)
    transports=[Transport(end,S[side]) for side,end in enumerate((a,b))]
    corners=sorted(step(solved,p)[:24] for p in a.core)
    ids={c:i for i,c in enumerate(corners)}
    pre=json.loads((ROOT/'results/global-checker-six-run-preflight.json').read_text())
    five=json.loads((ROOT/'results/global-checker-five-run-join.json').read_text())
    setup=monotonic()-start
    out=[]
    for row,old in zip(pre['bodies'],five['bodies']):
        assert row['slice']==old['slice']
        body=bytes.fromhex(old['body'])
        target=bytes(24)+body
        prior={}
        for line in gzip.open(ROOT/f"results/global-checker-five-run-s{row['slice']}.tsv.gz",'rt'):
            v=line.strip().split('\t')
            if v[1]!='-':prior[int(v[0])]=int(v[1])
        best={}
        orders=[]
        for side,(left,right) in enumerate(((a,b),(b,a))):
            price,frame,trits=row['orders'][side]['cheapest_edge_tuple']
            found,stats=join_tuple(target,side,frame,trits,left,right,transports,ids)
            orders.append(dict(side=side,frame=frame,trits=trits,edge_lower=price,
                               covered23=len(found),**stats))
            for ix,(cost,path) in found.items():
                if ix not in best or cost<best[ix][0]:best[ix]=(cost,side,path)
        raw=[]
        for ix in range(11520):
            if ix not in best:raw.append(f'{ix}\t-\n');continue
            cost,side,path=best[ix]
            c,i,d,j,e,k,f,l,g,m,h,n,rr=path
            left,right=((a,b),(b,a))[side]
            word=(left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)
                  +right.path(81*f+l)+left.path(81*g+m)+right.path(81*h+n))
            state=corners[ix]+body
            assert len(word)==cost and step(play(solved,word),rotations[rr])==state
            sol=rename(rotations[rr],undo(word))
            check(state,sol,23)
            raw.append(f'{ix}\t{cost}\t{side}\t'+','.join(map(str,path))+'\t'
                       +''.join(format(v,'x') for v in sol)+'\n')
        raw=''.join(raw).encode()
        (ROOT/f"results/global-checker-six-run-control-s{row['slice']}.tsv.gz").write_bytes(gzip.compress(raw,mtime=0))
        shared=best.keys() & prior.keys()
        out.append(dict(slice=row['slice'],orders=orders,covered23=len(best),
            covered21=sum(v[0]<=21 for v in best.values()),
            new_vs_five23=len(best)-len(shared),overlap_five23=len(shared),
            new_vs_five21=sum(v[0]<=21 and prior.get(ix,255)>21 for ix,v in best.items()),
            ledger_sha256=sha256(raw).hexdigest(),dual_replayed=len(best)))
    return dict(bodies=out,setup_seconds=round(setup,3),
        total_seconds=round(monotonic()-start,3),
        scope='One cheapest-edge-bound tuple per starting order and body. '
              'Exact full-state joins within those four tuples only. '
              'No claim of complete six-run coverage.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
