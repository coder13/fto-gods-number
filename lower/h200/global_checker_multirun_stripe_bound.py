"""Uniform upper bound for a fixed trit schedule with short priced runs."""
from collections import Counter
import json
from pathlib import Path
from time import monotonic
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import moves,rotations,solved,identity,step
from global_checker_interleaved_fiber import proj
ROOT=Path(__file__).resolve().parent
N=369600*11520

def multiply(a,b,limit):
    c=Counter()
    for d,n in a.items():
        for e,m in b.items():
            if d+e<=limit:c[d+e]+=n*m
    return c

def bound(k,budget,types):
    # Every run's trit-price polynomial is coefficientwise dominated by
    # one of the two maximal polynomials. Enumerate their multiplicities.
    powers=[]
    for p in types:
        a=[Counter({0:1})]
        for _ in range(k):a.append(multiply(a[-1],p,budget))
        powers.append(a)
    vals=[sum(multiply(powers[0][i],powers[1][k-i],budget).values())
          for i in range(k+1)]
    return max(vals),vals.index(max(vals))

def shallow_check(e,faces,hist):
    # Independent full-permutation BFS to depth 3, with edge action identifying
    # the trit. This checks the price vectors used by the uniform bound.
    edge=tuple(range(24,36))
    lookup={proj(p,edge):i for i,p in enumerate(e.trit)}
    assert len(lookup)==81
    seen={identity};layer=[identity];actual=[Counter() for _ in range(81)]
    for d in range(1,4):
        nxt=[]
        for p in layer:
            for f in faces:
                for m in (f,f+8):
                    q=step(p,moves[m])
                    if q not in seen:
                        seen.add(q);nxt.append(q)
                        actual[lookup[proj(q,edge)]][d]+=1
        layer=nxt
    assert actual==hist
    return len(seen)

def main():
    start=monotonic()
    assert all({p[i] for i in sites}==set(sites)
               for p in moves+rotations for sites in S)
    assert all(sorted(Counter(solved[i] for i in sites).values())==[3]*4
               for sites in S)
    types=(Counter({2:2,3:2}),Counter({1:1,3:6}))
    observed=[];shallow=[]
    for fs in (A,B):
        e=End(fs);hist=[Counter() for _ in range(81)]
        for x,d in enumerate(e.depth):
            if 1<=d<=3:hist[x%81][d]+=1
        vectors=sorted(set(tuple(h[d] for d in (1,2,3)) for h in hist))
        pareto=[v for v in vectors if not any(v!=w and all(a<=b for a,b in zip(v,w))
                                               for w in vectors)]
        assert set(pareto)=={(0,2,2),(1,0,6)}
        observed.append(pareto)
        shallow.append(shallow_check(e,fs,hist))
    rows=[]
    for budget in (21,23):
        for k in range(2,budget+1):
            u,n=bound(k,budget,types)
            rows.append(dict(budget=budget,runs=k,upper=u,
                dominant_type0_runs=n,percent=100*u/N))
    best={str(b):max((r for r in rows if r['budget']==b),key=lambda r:r['upper'])
          for b in (21,23)}
    result=dict(stripe_population=N,run_cap=3,pareto_price_vectors=observed,
        rows=rows,best_over_run_counts=best,shallow_bfs_states=shallow,
        min_schedules={b:(N+r['upper']-1)//r['upper'] for b,r in best.items()},
        seconds=round(monotonic()-start,3),
        scope='One schedule fixes the goal frame, starting board and all edge '
              'trits. The stripe fixes physical edge and side-0 palette, with '
              'side-1 palette and corners free. Each nonempty run costs 1–3. '
              'The bound ignores edge, center and corner collisions and counts '
              'priced core tuples. Legal-product census and native prices are '
              'computational premises.')
    (ROOT/'results/global-checker-multirun-stripe-bound.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(best=best,min_schedules=result['min_schedules']),indent=2))
if __name__=='__main__':main()
