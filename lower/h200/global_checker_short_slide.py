"""Capped-run upper bound with safe single-generator slides."""
import json,subprocess,tempfile
from collections import Counter
from pathlib import Path
from time import monotonic
from global_checker_run_frontier import profile, A, B, POP
ROOT=Path(__file__).resolve().parent

def main():
    start=monotonic()
    ps=[profile(A,B)[0],profile(B,A)[0]]
    data='7\n'
    for p in ps:
        h=Counter()
        for (d,r,c),n in p.items():
            if d<=7:h[d,r,c]+=n
        data+=str(len(h))+'\n'
        data+=''.join(' '.join(map(str,(*k,n)))+'\n' for k,n in sorted(h.items()))
    with tempfile.TemporaryDirectory(prefix='fto-short-slide-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_short_slide_dp.cpp'),'-o',exe],check=True,timeout=30)
        out=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=25).stdout
    t={(int(b),int(k)):int(a)+int(c) for b,k,a,c in (s.split() for s in out.splitlines())}
    rows=[]
    for budget in (21,23):
        cum=12
        for k in range(1,13):
            cum+=12*t[budget,k]
            rows.append(dict(budget=budget,runs=k,upper=cum,percent=100*cum/POP))
    res=dict(cap=7,population_fixed_frame=POP,rows=rows,seconds=round(monotonic()-start,3),
        scope='At most k alternating nonempty runs, each priced at most 7. '
        'Normalize minimum cost, fewest runs, then lexicographically smallest '
        'run lengths within this capped language. A slide is required only '
        'when the source retains a move and the destination has spare capacity. '
        'Counts tuples, not unique physical states. Native prices and census '
        'are computational premises.')
    (ROOT/'results/global-checker-short-slide.json').write_text(json.dumps(res,indent=2)+'\n')
    print(json.dumps([(r['budget'],r['runs'],round(r['percent'],6)) for r in rows]))
if __name__=='__main__':main()
