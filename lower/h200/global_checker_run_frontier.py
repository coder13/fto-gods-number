"""Bound k-run coverage after sliding commuting moves across interior runs.

This counts labelled subgroup-action tuples, not distinct visible states.
All distances and commutators are checked in the native 60-site model.
"""
import argparse,json
from collections import Counter,defaultdict
from pathlib import Path
from time import monotonic
from global_checker_route import A,B,End,factor
from global_checker_interleaved_fiber import mul
from model import moves,identity

POP=376897600550338560000000
PAD=bytes(196)

def profile(faces,other):
    end=End(faces)
    support=set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
    _,ca=factor(end.moves,set(identity)-support)
    _,ta=factor(end.moves,support)
    assert len(ca)==11520 and len(ta)==81
    # Right multiplication by either signed generator of a face.
    rows=Counter()
    other_moves=[moves[f] for f in other]
    other_pads=[p+PAD for p in other_moves]
    for c,pc in enumerate(end.core):
      for t,pt in enumerate(end.trit):
        idx=81*c+t
        d=end.depth[idx]
        if d==0:continue
        right=0
        for j,m in enumerate(end.moves):
            nxt=81*ca[c][j]+ta[t][j]
            if end.depth[nxt]==d-1:right|=1<<faces.index(m%8)
        assert right
        p=mul(pc,pt);pp=p+PAD
        comm=0
        for j,(q,qp) in enumerate(zip(other_moves,other_pads)):
            if p.translate(qp)==q.translate(pp):
                comm|=1<<j
        rows[d,right,comm]+=1
    assert sum(rows.values())==933119
    return rows,bytes(end.depth)

def calculate(profiles,kmax,budget):
    # dp represents a sequence with all transitions constrained.
    # Append one unconstrained final run to count each requested length.
    totals={}
    for first in range(2):
        p=profiles[first]
        dp=Counter()
        for (d,r,c),n in p.items():
            if d<=budget:dp[d,r]+=n
        for k in range(1,kmax+1):
            if k==1:
                totals[first,k]=sum(dp.values())
            else:
                side=(first+k-1)%2
                hist=Counter()
                for (d,r,c),n in profiles[side].items():hist[d]+=n
                totals[first,k]=sum(n*m for (d,r),n in dp.items()
                                    for e,m in hist.items() if d+e<=budget)
            if k==kmax:break
            if k==1:continue
            side=(first+k-1)%2
            # The previous right mask is in the previous board's indexing.
            nxt=Counter()
            for (d,r),n in dp.items():
                for (e,s,c),m in profiles[side].items():
                    if d+e<=budget and not r&c:nxt[d+e,s]+=n*m
            dp=nxt
    return totals

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--max-runs',type=int,default=7,choices=range(1,10))
    args=ap.parse_args();start=monotonic()
    a,_=profile(A,B);b,_=profile(B,A);profiles=(a,b)
    rows=[]
    for budget in (21,23):
        t=calculate(profiles,args.max_runs,budget)
        cumulative=12
        for k in range(1,args.max_runs+1):
            exact=12*(t[0,k]+t[1,k])
            cumulative+=exact
            rows.append(dict(budget=budget,runs=k,tuples_exact_runs=exact,
                             upper=cumulative,percent=100*cumulative/POP))
    result=dict(population_fixed_frame=POP,rows=rows,
        categories=[len(a),len(b)],seconds=round(monotonic()-start,3),
        scope='Upper bound on fixed-frame states reached within budget using at most '
              'k alternating checkerboard runs, over all 12 goal frames. Counts '
              'tuples with multiplicity after a necessary sliding condition. '
              'Native labelled prices and legal-product census are computational premises.')
    out=Path(__file__).resolve().parent/'results/global-checker-run-frontier.json'
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
