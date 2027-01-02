"""Upper bounds for the union of all capped-price alternating runs."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json,subprocess,tempfile
from global_checker_run_frontier import profile,A,B,POP
ROOT=Path(__file__).resolve().parent

def calculate(ps,cap,exe):
    data=str(cap)+'\n'
    for p in ps:
        h=Counter()
        for (d,r,c),n in p.items():
            if d<=cap:h[d,r,c]+=n
        data+=str(len(h))+'\n'
        data+=''.join(' '.join(map(str,(*k,n)))+'\n' for k,n in sorted(h.items()))
    out=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=20).stdout
    return {(int(b),int(k)):int(a)+int(c) for b,k,a,c in
            (line.split() for line in out.splitlines())}

def main():
    t=monotonic();ps=[profile(A,B)[0],profile(B,A)[0]]
    rows=[]
    with tempfile.TemporaryDirectory(prefix='fto-all-short-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_all_short_dp.cpp'),
                        '-o',exe],check=True,timeout=30)
        for cap in (2,3):
            counts=calculate(ps,cap,exe)
            for budget in (21,23):
                cum=12
                for k in range(1,budget+1):
                    cum+=12*counts[budget,k]
                    rows.append(dict(run_cap=cap,budget=budget,runs=k,upper=cum,
                                     percent=100*cum/POP))
    result=dict(population_fixed_frame=POP,rows=rows,seconds=round(monotonic()-t,3),
        scope='Upper bound over all frames and starts for routes with at most '
              'k nonidentity alternating runs of exact subgroup price ≤ cap. '
              'Counts tuples after necessary safe slides, not distinct states. '
              'Prices and legal-product census are native computational premises.')
    (ROOT/'results/global-checker-all-short.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in rows:
        if r['runs']==r['budget']:print(r)
if __name__=='__main__':main()
