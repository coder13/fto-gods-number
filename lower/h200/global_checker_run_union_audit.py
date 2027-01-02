"""Independent shallow physical enumeration of the union-bound partition."""
from pathlib import Path
from collections import Counter
import json,subprocess,tempfile
from global_checker_route import A,B
from global_checker_run_union import calculate
from model import identity,moves,step
ROOT=Path(__file__).resolve().parent
SIDE={f:s for s,fs in enumerate((A,B)) for f in fs}

def profiles(depth):
    out=[]
    for faces,other in ((A,B),(B,A)):
        d={identity:0};layer=[identity]
        for k in range(1,depth+1):
            nxt=[]
            for p in layer:
                for f in faces:
                    for m in (f,f+8):
                        q=step(p,moves[m])
                        if q not in d:d[q]=k;nxt.append(q)
            layer=nxt
        h=Counter()
        for p,n in d.items():
            if not n:continue
            r=sum(1<<i for i,f in enumerate(faces)
                  if any(d.get(step(p,moves[m^8]),99)==n-1 for m in (f,f+8)))
            c=sum(1<<i for i,f in enumerate(other)
                  if step(p,moves[f])==step(moves[f],p))
            h[n,r,c]+=1
        out.append(h)
    return out

def main():
    ps=profiles(4)
    with tempfile.TemporaryDirectory(prefix='fto-union-audit-') as td:
        src=Path(td)/'count.cpp';exe=str(Path(td)/'count')
        src.write_text((ROOT/'global_checker_run_union_dp.cpp').read_text()
                       .replace('for(int budget:{21,23})','for(int budget:{4})'))
        subprocess.run(['c++','-O2','-std=c++17',str(src),'-o',exe],check=True)
        by={e:calculate(ps,exe,1,e,4) for e in range(5)}
    seen=[set([identity]) for _ in range(2)]
    layer=[(identity,())]
    for _ in range(4):
        nxt=[]
        for p,w in layer:
            for m,q in enumerate(moves):
                v=w+(m,);x=step(p,q);nxt.append((x,v))
                lens=[]
                for a in v:
                    if not lens or SIDE[a%8]!=SIDE[prev%8]:lens.append(0)
                    lens[-1]+=1;prev=a
                k=len(lens);ex=sum(max(0,d-1) for d in lens)
                for i,limit in enumerate((3,4)):
                    if k<=2 or k+ex<=limit:seen[i].add(x)
        layer=nxt
    rows=[]
    for i,limit in enumerate((3,4)):
        charged=1+sum(by[e][4,k,e] for e in range(limit) for k in range(1,limit-e+1))
        # Normalized unrestricted <=2 runs, excluding scores already charged.
        extra=sum(n for (b,k,e),n in by[4].items() if b==4 and k<=2 and k+e>limit)
        # For limit 4, all shallow raw words already have score <=4 except
        # those with score >4; the same partition still applies.
        upper=charged+extra
        assert len(seen[i])<=upper,(limit,len(seen[i]),upper)
        rows.append(dict(score_limit=limit,distinct_labelled_endpoints=len(seen[i]),
                         tuple_upper=upper))
    out=dict(depth=4,threshold=1,unrestricted_runs=2,rows=rows,
             scope='One fixed labelled start; exhaustive full-permutation words, no frame multiplier.')
    (ROOT/'results/global-checker-run-union-audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
