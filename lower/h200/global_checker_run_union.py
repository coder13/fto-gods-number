"""Upper bound for charged short-run routes union unrestricted <=5 runs."""
from pathlib import Path
from time import monotonic
import json,subprocess,tempfile
from global_checker_run_excess import calculate
from global_checker_run_frontier import profile,A,B,POP
ROOT=Path(__file__).resolve().parent

def main():
    t=monotonic();ps=[profile(A,B)[0],profile(B,A)[0]]
    with tempfile.TemporaryDirectory(prefix='fto-run-union-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_run_union_dp.cpp'),
                        '-o',exe],check=True,timeout=30)
        counts=calculate(ps,exe,3,23,5)
    base=json.loads((ROOT/'results/global-checker-run-excess.json').read_text())
    rows=[]
    for budget in (21,23):
        old=next(x['upper'] for x in base['unions'] if x['budget']==budget
                 and x['base_runs']==9 and x['max_excess']==8)
        # Normalize in the unrestricted <=5-run language. If the normalized
        # score is <=9, the endpoint was already in the first language.
        extra=12*sum(n for (b,k,e),n in counts.items()
                     if b==budget and k+e>9)
        upper=old+extra
        rows.append(dict(budget=budget,charged_upper=old,
                         unrestricted_extra_tuple_upper=extra,upper=upper,
                         percent=100*upper/POP,complement_lower=max(0,POP-upper)))
    result=dict(population_fixed_frame=POP,rows=rows,seconds=round(monotonic()-t,3),
        scope='Union of k+sum(max(0,d_i-3)) <= 9 and unrestricted k <= 5. '
              'Only normalized unrestricted tuples with score > 9 are added. '
              'Counts are upper bounds, not exact distinct coverage.')
    (ROOT/'results/global-checker-run-union.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':main()
