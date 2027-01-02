"""Priced upper bound on four-run states across one complete palette stripe.

A stripe fixes the edge and S[0] palette and varies S[1] and corners.
Counts factorizations, not distinct states. Every represented state has at
least one counted factorization, so the sum is an upper bound on the union.
"""
from collections import Counter
from hashlib import sha256
from time import monotonic
import json
from global_checker_adaptive_stripe import edge_tuples
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,proj
from global_checker_unseamed_three_run import act
from global_checker_route import A,B,End
from model import moves,rotations,solved,step,play

def capacity(target,a,b,budgets):
    totals=Counter()
    rows=[]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        rs,ls=S[side],S[1-side]
        lc=[proj(p,rs) for p in left.core]
        lci=[inv(p) for p in lc]
        rc=[proj(p,ls) for p in right.core]
        rci=[inv(p) for p in rc]
        lt=[proj(p,ls) for p in left.trit]
        rt=[proj(p,rs) for p in right.trit]
        for rr,i,j,k,l,lower in edge_tuples(left,right,target):
            if lower>max(budgets):continue
            y=step(target,inv(rotations[rr]))
            if side==0:
                # Match the fixed S[0] palette on the R sites.
                src={act(bytes(solved[h] for h in rs),p):c for c,p in enumerate(lc)}
                assert len(src)==11520
                z=act(bytes(y[h] for h in rs),inv(rt[l]))
                fixed=Counter()
                for e,p in enumerate(lci):
                    c=src.get(act(act(z,p),inv(rt[j])))
                    if c is not None:
                        fixed[left.depth[81*c+i]+left.depth[81*e+k]]+=1
                first=Counter(right.depth[81*d+j] for d in range(11520))
                second=Counter(right.depth[81*f+l] for f in range(11520))
            else:
                # Match the fixed S[0] palette on the L sites.
                bi=act(bytes(solved[h] for h in ls),lt[i])
                src={act(bi,p):d for d,p in enumerate(rc)}
                assert len(src)==11520
                yb=bytes(y[h] for h in ls)
                fixed=Counter()
                for f,p in enumerate(rci):
                    d=src.get(act(act(yb,p),inv(lt[k])))
                    if d is not None:
                        fixed[right.depth[81*d+j]+right.depth[81*f+l]]+=1
                first=Counter(left.depth[81*c+i] for c in range(11520))
                second=Counter(left.depth[81*e+k] for e in range(11520))
            counts={}
            for budget in budgets:
                n=sum(nc*nd*nf for c,nc in fixed.items()
                      for d,nd in first.items() for f,nf in second.items()
                      if c+d+f<=budget)
                totals[budget]+=n
                counts[str(budget)]=n
            rows.append(dict(order=side,frame=rr,trits=[i,j,k,l],
                fixed_pair_hist=dict(sorted(fixed.items())),
                free_first_hist=dict(sorted(first.items())),
                free_second_hist=dict(sorted(second.items())),representations=counts))
    return dict(totals=totals,rows=rows)

def main():
    start=monotonic()
    a,b=End(A),End(B)
    source=ROOT/'results/global-checker-four-run-compressed.json'
    target=bytes.fromhex(json.loads(source.read_text())['physical_samples'][0]['state'])
    assert all(all(set(r[h] for h in s)==set(s) for s in S) for r in rotations)
    result=capacity(target,a,b,(21,23))
    population=369600*11520
    # Shallow full-state BFS on a planted stripe. Count distinct states, not
    # words, as a one-sided independent check on the representation bound.
    planted=step(play(solved,[0,3,1,4]),rotations[3])
    bound=capacity(planted,a,b,(4,))['totals'][4]
    frontier={solved}; visited={solved}
    for _ in range(4):
        nxt={step(x,m) for x in frontier for m in moves}-visited
        visited.update(nxt); frontier=nxt
    states=set()
    fixed=bytes(planted[h] for h in S[0])
    for x in visited:
      for r in rotations:
        y=step(x,r)
        if y[24:36]==planted[24:36] and bytes(y[h] for h in S[0])==fixed:
            states.add(y)
    assert 0<len(states)<=bound
    old=json.loads((ROOT/'results/global-checker-adaptive-four-run-21.json').read_text())
    assert old['covered']<=result['totals'][21]
    return dict(input_sha256=sha256(source.read_bytes()).hexdigest(),
        edge=target[24:36].hex(),fixed_side=0,
        fixed_palette=bytes(target[h] for h in S[0]).hex(),
        population=population,representation_upper=result['totals'],
        uncovered_lower={str(k):population-v for k,v in result['totals'].items()},
        rows=result['rows'],shallow_control=dict(depth=4,distinct=len(states),bound=bound),
        seconds=round(monotonic()-start,3),
        scope='All four-run words in either order, all 12 frames, priced by '
              'shortest subgroup run. Upper counts representations with multiplicity. '
              'Full population uses the legal-product premise. Other run counts are unrestricted.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
