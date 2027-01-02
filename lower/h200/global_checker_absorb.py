"""Check disjointness of coloured H and H a± and the H distance histogram."""
from pathlib import Path
import argparse,json,subprocess,tempfile
from model import moves,solved,require
from global_checker_route import A,B

def run():
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'absorb'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        out=subprocess.check_output([str(exe)],input=' '.join(str(x) for m in (*moves,solved) for x in m),text=True)
    hist={};checks=[]
    for line in out.splitlines():
        kind,*nums=line.split();v=list(map(int,nums))
        if kind=='hist':hist[v[0]]=v[1:]
        elif kind=='check':checks.append(v)
        else:raise ValueError(kind)
    require(set(hist)=={0,1} and hist[0]==hist[1] and sum(hist[0])==933120,'histograms')
    require({(s,a) for s,a,n in checks}=={(s,f+v) for s,side in enumerate((B,A))
            for f in side for v in (0,8)} and len(checks)==16 and all(n==0 for _,_,n in checks),'disjointness')
    return dict(histogram=hist[0],checks=checks)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    out=json.dumps(run(),indent=2)+'\n'
    if a.output:
        with a.output.open('x') as f:f.write(out)
    print(out,end='')
