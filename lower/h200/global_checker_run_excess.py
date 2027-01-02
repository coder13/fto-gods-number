"""Bound alternating routes by total run price above a threshold."""
from pathlib import Path
from time import monotonic
import json,subprocess,tempfile
from collections import Counter
from global_checker_run_frontier import profile,A,B,POP
ROOT=Path(__file__).resolve().parent

def calculate(ps,exe,L,E,K):
    data=f'{L} {E} {K}\n'
    for p in ps:
        h=Counter()
        for (d,r,c),n in p.items():h[d,r,c]+=n
        data+=str(len(h))+'\n'
        data+=''.join(' '.join(map(str,(*k,n)))+'\n' for k,n in sorted(h.items()))
    out=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=20).stdout
    return {(int(b),int(k),int(e)):int(a)+int(c) for b,k,e,a,c in
            (line.split() for line in out.splitlines())}

def main():
    start=monotonic();ps=[profile(A,B)[0],profile(B,A)[0]];rows=[];hist=[]
    configs=tuple((3,e) for e in range(9))
    with tempfile.TemporaryDirectory(prefix='fto-run-excess-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_run_excess_dp.cpp'),
                        '-o',exe],check=True,timeout=30)
        for L,E in configs:
            kmax=10 if E<=4 else 9-E
            counts=calculate(ps,exe,L,E,kmax)
            for budget in (21,23):
                for k in range(1,kmax+1):
                    for e in range(E+1):
                        hist.append(dict(short_cap=L,limit=E,budget=budget,excess=e,
                                         runs=k,upper=12*counts[budget,k,e]))
                cum=12
                for k in range(1,kmax+1):
                    cum+=12*sum(counts[budget,k,e] for e in range(E+1))
                    rows.append(dict(short_cap=L,excess_budget=E,budget=budget,runs=k,
                                     upper=cum,percent=100*cum/POP))
    old=json.loads((ROOT/'results/global-checker-all-short.json').read_text())
    prior={(r['budget'],r['runs']):r['upper'] for r in old['rows'] if r['run_cap']==3}
    assert all(r['upper']==prior[r['budget'],r['runs']] for r in rows
               if r['short_cap']==3 and r['excess_budget']==0)
    unions=[]
    for budget in (21,23):
        for cap in (7,8,9):
            for maxex in range(min(8,cap-1)+1):
                # A route in bucket e has at most cap-e runs and excess e.
                # Normalize in the larger <=e language. If excess drops, the
                # endpoint belongs to an earlier bucket.
                pieces=[sum(h['upper'] for h in hist
                            if h['short_cap']==3 and h['limit']==e
                            and h['budget']==budget and h['excess']==e
                            and h['runs']<=cap-e) for e in range(maxex+1)]
                upper=12+sum(pieces)
                unions.append(dict(budget=budget,base_runs=cap,max_excess=maxex,
                                   pieces=pieces,upper=upper,percent=100*upper/POP))
    res=dict(population_fixed_frame=POP,rows=rows,hist=hist,unions=unions,seconds=round(monotonic()-start,3),
        scope='At most k alternating nonidentity runs with sum(max(0,d-L)) <= E. '
              'Counts action tuples after safe slides, not distinct states. '
              'Native prices and legal-product census are computational premises.')
    (ROOT/'results/global-checker-run-excess.json').write_text(json.dumps(res,indent=2)+'\n')
    for r in unions:
        if r['budget']==23 and r['base_runs']==9:print(r)
    for r in rows:
        if r['budget']==23 and r['runs'] in (7,8,9) and r['percent']<100:print(r)
if __name__=='__main__':main()
