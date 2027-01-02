"""Bound six-run routes using full intersections for one-turn middle runs."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from itertools import accumulate
from time import perf_counter

from global_checker_cells import HIST, TOTAL
from global_checker_cross import swap_check
from global_checker_triples_capacity import conv
from model import moves, require

HERE=Path(__file__).resolve().parent


def native():
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'count'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),
                        '-o',str(exe)],check=True)
        data='\n'.join(' '.join(map(str,m)) for m in moves)
        return subprocess.run([exe],input=data,text=True,capture_output=True,
                              check=True).stdout.splitlines()


def report(lines, two):
    swap_check()
    rows=[s.split() for s in lines if s.startswith('middle ')]
    require(len(rows)==8 and {int(r[1]) for r in rows}=={3,4,6,7,11,12,14,15}
            and all(r[0]=='middle' and r[2]=='k' and r[4]=='profiles'
                    and r[7]=='cap' and len(r)==31 for r in rows),'native rows')
    caps=[sum(int(r[8+t]) for r in rows) for t in range(23)]
    require(caps==sorted(caps),'cumulative bound')
    one=[0]+HIST[1:]
    outer=conv(one,one,23)
    raw=conv(outer,one,23)
    inc=[caps[0]]+[b-a for a,b in zip(caps,caps[1:])]
    fixed2=list(map(int,two['fixed_middle_histogram']))
    three=json.loads((HERE/'global_checker_middle3.json').read_text())
    fixed3=list(map(int,three['fixed_three_middle_histogram']))
    old=raw[:]
    for length,fixed in ((2,fixed2),(3,fixed3)):
        for d in range(length,24):
            old[d]+=fixed[d]-HIST[length]*outer[d-length]
    new=old[:]
    for d in range(1,24):
        new[d]+=inc[d-1]-8*outer[d-1]
    require(min(new)>=0 and all(a<=b for a,b in zip(accumulate(new),accumulate(old))),
            'cumulative triple bound')
    out=[]
    cumulative=[1,1]
    for runs in range(1,7):
        for which,poly in enumerate((old,new)):
            p=[1]+[0]*23
            for _ in range(runs//3):p=conv(p,poly,23)
            for _ in range(runs%3):p=conv(p,one,23)
            cumulative[which]+=2*sum(p)
        out.append(dict(runs=runs,prior=str(cumulative[0]),bound=str(cumulative[1]),
                        fraction=cumulative[1]/TOTAL))
    require(out[-1]['prior']==str(three['rows'][-1]['bound']),'prior reconciliation')
    return dict(rows=out,middle_caps=rows,scope='At most six alternating runs, '
                'labelled products, budget 23. One-turn middle uses full intersection '
                'cosets and cumulative distance capacities. No unrestricted distance claim.')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--two-report',type=Path)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    start=perf_counter()
    if a.two_report:
        two=json.loads(a.two_report.read_text())
    else:
        two=json.loads(subprocess.check_output(
            ['python3','-B',str(HERE/'global_checker_two_middle.py')],text=True))
    result=report(native(),two)
    result['seconds']=perf_counter()-start
    text=json.dumps(result,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text,end='')

if __name__=='__main__':main()
