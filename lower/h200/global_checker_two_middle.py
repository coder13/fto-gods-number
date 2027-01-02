"""Bound costed checkerboard triples using fixed two-turn middle involutions."""
import json
from pathlib import Path
import subprocess
import tempfile
import time
from model import moves
from global_checker_cells import HIST,TOTAL
from global_checker_run_ceiling import count
from global_checker_triples_capacity import conv

def main():
    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'count'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        data='\n'.join(' '.join(map(str,m)) for m in moves)
        out=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=180).stdout.splitlines()
    if out[0]!='middles 48': raise ValueError(out[0])
    fixed=list(map(int,out[1].split()[1:]))
    one=[0]+HIST[1:]
    raw=conv(conv(one,one,23),one,23)
    outer=conv(one,one,23)
    # Raw contributions of all length-two middle elements.
    reduced=[raw[d]-HIST[2]*outer[d-2]+fixed[d] if d>=2 else raw[d] for d in range(24)]
    if any(not 0<=a<=b for a,b in zip(reduced,raw)): raise ValueError('invalid bound')
    total=1; rows=[]
    old=1
    for runs in range(1,7):
        a=[1]+[0]*23
        for _ in range(runs//3): a=conv(a,reduced,23)
        for _ in range(runs%3): a=conv(a,one,23)
        b=[1]+[0]*23
        for _ in range(runs): b=conv(b,one,23)
        total+=2*sum(a);old+=2*sum(b)
        rows.append(dict(runs=runs,raw=str(old),bounded=str(total),fraction=total/TOTAL))
    print(json.dumps(dict(seconds=time.perf_counter()-start,rows=rows,
      fixed_middle_histogram=list(map(str,fixed)),
      scope='Upper bound via one involution per length-two middle; disjoint triples of alternating runs. No global coverage claim.'),indent=2))
if __name__=='__main__':main()
