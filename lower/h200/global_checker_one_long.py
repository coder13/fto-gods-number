"""Bound routes with at most M long runs, allowing all prices."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json,subprocess,tempfile
from global_checker_run_frontier import profile,A,B,POP
ROOT=Path(__file__).resolve().parent

def calculate(ps,exe,L,M,K):
    data=f'{L} {M} {K}\n'
    for p in ps:
        h=Counter()
        for (d,r,c),n in p.items():h[d,r,c]+=n
        data+=str(len(h))+'\n'
        data+=''.join(' '.join(map(str,(*k,n)))+'\n' for k,n in sorted(h.items()))
    out=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=20).stdout
    return {(int(b),int(k)):int(a)+int(c) for b,k,a,c in
            (line.split() for line in out.splitlines())}

def main():
    start=monotonic();ps=[profile(A,B)[0],profile(B,A)[0]];rows=[]
    configs=((3,0),(3,1),(3,2),(4,1),(5,1))
    with tempfile.TemporaryDirectory(prefix='fto-one-long-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_one_long_dp.cpp'),
                        '-o',exe],check=True,timeout=30)
        for L,M in configs:
            counts=calculate(ps,exe,L,M,8)
            for budget in (21,23):
                cum=12
                for k in range(1,9):
                    cum+=12*counts[budget,k]
                    rows.append(dict(short_cap=L,max_long=M,budget=budget,runs=k,
                                     upper=cum,percent=100*cum/POP))
    old=json.loads((ROOT/'results/global-checker-all-short.json').read_text())
    prior={(r['budget'],r['runs']):r['upper'] for r in old['rows'] if r['run_cap']==3}
    assert all(r['upper']==prior[r['budget'],r['runs']] for r in rows
               if r['short_cap']==3 and r['max_long']==0)
    res=dict(population_fixed_frame=POP,rows=rows,seconds=round(monotonic()-start,3),
        scope='All alternating routes with at most k nonidentity runs and at '
              'most M runs priced above L. Safe slides preserve the long-run '
              'count. Counts tuples, not distinct states; native prices and '
              'legal-product census are computational premises.')
    (ROOT/'results/global-checker-one-long.json').write_text(json.dumps(res,indent=2)+'\n')
    for r in rows:
        if r['runs'] in (6,7,8) and r['percent']<100:print(r)
if __name__=='__main__':main()
