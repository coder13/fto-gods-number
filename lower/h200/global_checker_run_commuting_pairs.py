"""Count commuting adjacent checkerboard actions and bound run languages.

A shortest, then fewest-run representation with at least three runs
cannot have adjacent commuting full actions. Charge exact subgroup prices.
"""
import json,subprocess,tempfile
from collections import Counter
from pathlib import Path
from time import monotonic
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import step
ROOT=Path(__file__).resolve().parent
POP=376897600550338560000000

def conv(a,b,D):
    c=Counter()
    for x,n in a.items():
        for y,m in b.items():
            if x+y<=D:c[x+y]+=n*m
    return c

def main():
    start=monotonic()
    a,b=End(A),End(B)
    with tempfile.TemporaryDirectory(prefix='fto-commuting-runs-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_run_commuting_pairs.cpp'),'-o',exe],check=True,timeout=30)
        hdr=(' '.join(map(str,S[0]+S[1]))+'\n').encode()
        data=hdr+b''.join(a.core+a.trit+b.core+b.trit)+bytes(a.depth)+bytes(b.depth)
        proc=subprocess.run([exe],input=data,capture_output=True,check=True,timeout=45)
    vals=list(map(int,proc.stdout.split()))
    assert len(vals)==23+144
    h=Counter(dict(enumerate(vals[:23])))
    matrix=[vals[23+12*i:23+12*(i+1)] for i in range(12)]
    assert all(matrix[0][j]==matrix[j][0]==0 for j in range(12))
    assert all(h[d]==sum(matrix[i][j] for i in range(12) for j in range(12) if i+j==d) for d in range(23))
    ha=Counter(a.depth);hb=Counter(b.depth)
    allpairs=conv(ha,hb,22)
    assert all(0<=h[d]<=allpairs[d] for d in range(23))
    # Full, independent shallow check on actual 60-site permutations.
    aa=[(d,bytes(x)) for c,pc in enumerate(a.core) for t,pt in enumerate(a.trit)
        if 0<(d:=a.depth[81*c+t])<=3 for x in [step(pc,pt)]]
    bb=[(d,bytes(x)) for c,pc in enumerate(b.core) for t,pt in enumerate(b.trit)
        if 0<(d:=b.depth[81*c+t])<=3 for x in [step(pc,pt)]]
    brute=Counter()
    for d,p in aa:
        for e,q in bb:
            if step(p,q)==step(q,p):brute[d+e]+=1
    assert all(h[d]==brute[d] for d in range(4))
    # For r>=3 every adjacent pair must not commute. Count disjoint
    # pairs (1,2), (3,4), ... only. This is an optimistic bound.
    noncomm=Counter({d:allpairs[d]-h[d] for d in range(23)})
    assert ha==hb
    ha=Counter({d:n for d,n in ha.items() if d>0})
    hb=Counter({d:n for d,n in hb.items() if d>0})
    rows=[]
    for budget in (21,23):
      cum=12
      for r in range(1,8):
        if r==1:
            exact=24*sum(n for d,n in ha.items() if d<=budget)
        elif r==2:
            exact=24*sum(conv(ha,hb,budget).values())
        else:
            pairpower=Counter({0:1})
            for _ in range(r//2):pairpower=conv(pairpower,noncomm,budget)
            tail=ha if r%2 else Counter({0:1})
            exact=24*sum(conv(pairpower,tail,budget).values())
        cum+=exact
        rows.append(dict(budget=budget,runs=r,upper=cum,percent=100*cum/POP))
    result=dict(population_fixed_frame=POP,commuting_histogram=dict(sorted(h.items())),commuting_price_matrix=matrix,
        native_diagnostics=proc.stderr.decode().strip(),shallow_pair_controls=sum(brute.values()),
        rows=rows,seconds=round(monotonic()-start,3),
        scope='Necessary no-adjacent-commutation condition for minimum-run shortest routes. '
              'Only disjoint adjacent pairs are counted; tuples overcount physical states. '
              'Native group prices and product census are computational premises.')
    (ROOT/'results/global-checker-run-commuting-pairs.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(seconds=result['seconds'],diagnostics=result['native_diagnostics'],
                          percentages=[(r['budget'],r['runs'],round(r['percent'],6)) for r in rows]),indent=2))
if __name__=='__main__':main()
