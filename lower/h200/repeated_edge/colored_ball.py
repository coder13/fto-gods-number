"""Measure exact shallow colored-state projection sizes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import moves, solved, step


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--depth',type=int,default=6)
    a=p.parse_args()
    if a.output.exists() or not 1<=a.depth<=6:p.error('fresh output and depth 1..6 required')
    t=time.perf_counter()
    comm=[[step(moves[i],moves[j])==step(moves[j],moves[i])
           for j in range(8)] for i in range(8)]
    raw=b''.join(moves)+solved+bytes(int(x) for row in comm for x in row)
    with tempfile.TemporaryDirectory(prefix='fto-colored-ball-') as d:
        d=Path(d);(d/'input').write_bytes(raw)
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),
                        '-o',str(d/'scan')],check=True)
        r=subprocess.run([str(d/'scan'),str(d/'input'),str(a.depth)],
                         check=True,capture_output=True,text=True)
    names=['full','body','corners_edges','corners','centres','edges']
    hist={};multiplicity={}
    for line in r.stdout.splitlines():
        k,*counts=map(int,line.split())
        if len(counts)!=a.depth+4:raise ValueError('histogram')
        pairs,largest,groups=counts[-3:]
        hist[names[k]]=counts[:-3]
        multiplicity[names[k]]=dict(colliding_path_pairs=pairs,max_paths_per_key=largest,
                                    projected_keys=groups)
    # Independent unrestricted BFS at depth <= 3.
    state={solved:0};front={solved}
    for n in range(1,min(3,a.depth)+1):
        nxt={step(s,m) for s in front for m in moves}-state.keys()
        state.update({s:n for s in nxt});front=nxt
    projections=[lambda s:s,lambda s:s[24:],lambda s:s[:36],lambda s:s[:24],
                 lambda s:s[36:],lambda s:s[24:36]]
    for name,proj in zip(names,projections):
        seen=set()
        for n in range(min(3,a.depth)+1):
            current={proj(s) for s,d in state.items() if d<=n}
            if len(current-seen)!=hist[name][n]:raise ValueError('BFS control '+name)
            seen=current
    result=dict(scope='Fixed solved frame, exact colored-state projections. '
                      'Shells use minimum depth in each projection.',
                depth=a.depth,histograms=hist,multiplicity=multiplicity,
                totals={k:sum(v) for k,v in hist.items()},
                seconds=time.perf_counter()-t)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
