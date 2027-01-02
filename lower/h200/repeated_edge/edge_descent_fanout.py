"""Measure the bounded full-colour fanout of shortest edge descents."""
import argparse, gzip, json, random, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import corner_tree,moves,play,solved
from fibre_targets import rank10,decode10,sha

def edge_rank(x):
    p=[v-24 for v in x[24:36]]
    if sorted(p)!=list(range(12)): raise ValueError('edges')
    return rank10([p.index(i) for i in range(10)])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('indexed','body','distance','output'):p.add_argument(n,type=Path)
    p.add_argument('--count',type=int,default=64)
    p.add_argument('--cap',type=int,default=2000)
    a=p.parse_args()
    if a.output.exists() or a.count<1 or a.cap<1:p.error('fresh output and positive limits required')
    t=time.perf_counter()
    corners=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',corners[int(c)]+gaps[int(r)]) for r,c in (s.split() for s in f)]
    targets += [(f'body:{i}',bytes.fromhex(x)) for i,x in (s.split() for s in a.body.read_text().splitlines())]
    selected=sorted(random.Random(20270101).sample(range(len(targets)),min(a.count,len(targets))))
    targets=[targets[i] for i in selected]
    # Shallow controls independently enumerate all descending full states in Python.
    import mmap
    with a.distance.open('rb') as df:
        dist=mmap.mmap(df.fileno(),0,access=mmap.ACCESS_READ)
        if len(dist)!=239500800:raise ValueError('distance size')
        tr=[]
        for m in moves:
            v=[i-24 for i in m[24:36]];tr.append([v.index(i) for i in range(12)])
        controls=[]
        for i in range(12):
            x=play(solved,tuple(random.Random(100+i).randrange(16) for _ in range(i%5)))
            seen=set(); terminals=set()
            def visit(y):
                if y in seen:return
                seen.add(y)
                r=edge_rank(y)
                if not dist[r]:terminals.add(y);return
                for m,perm in enumerate(moves):
                    z=bytes(y[j] for j in perm)
                    if dist[edge_rank(z)]+1==dist[r]:visit(z)
            visit(x)
            controls.append((x,len(seen),len(terminals)))
        dist.close()
    with tempfile.TemporaryDirectory(prefix='fto-fanout-') as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'edge_descent_fanout.cpp'),'-o',str(d/'probe')],check=True)
        (d/'meta').write_bytes(solved+b''.join(moves))
        (d/'targets').write_bytes(b''.join(x for _,x in targets)+b''.join(x for x,_,_ in controls))
        prep=time.perf_counter()
        run=subprocess.run([str(d/'probe'),str(d/'meta'),str(a.distance),str(d/'targets'),str(max(a.cap,max(n for _,n,_ in controls)+1))],capture_output=True,text=True,check=True)
    rows=[list(map(int,s.split())) for s in run.stdout.splitlines()]
    if len(rows)!=len(targets)+len(controls):raise ValueError('row count')
    for row,(_,n,k) in zip(rows[len(targets):],controls):
        if row[2]!=n or row[3]!=k or row[6]:raise ValueError('control mismatch')
    results=[dict(id=name,edge_distance=r[1],states=r[2],terminals=r[3],transitions=r[4],duplicates=r[5],truncated=bool(r[6])) for (name,_),r in zip(targets,rows)]
    report=dict(scope='Identity frame only; shortest edge descents, full-colour dedup; no solution or global coverage claim. Truncated counts are lower bounds.',
        seed=20270101,cap=a.cap,controls=len(controls),targets=results,
        complete=sum(not r['truncated'] for r in results),states=sum(r['states'] for r in results),
        terminals=sum(r['terminals'] for r in results),seconds=dict(preparation=prep-t,native=time.perf_counter()-prep),
        inputs={str(q):sha(q) for q in (a.indexed,a.body,a.distance)})
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('targets','inputs')},indent=2))
if __name__=='__main__':main()
