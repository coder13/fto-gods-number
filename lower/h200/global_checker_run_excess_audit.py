"""Shallow full-permutation check of the priced mixed-run normal form."""
from functools import reduce
from pathlib import Path
import json
from global_checker_route import A,B
from model import identity,moves,step

ROOT=Path(__file__).resolve().parent
SIDE={f:s for s,fs in enumerate((A,B)) for f in fs}
CONFIG=((1,0),(1,1),(2,1),(2,2),(3,1))

def runs(w):
    out=[]
    for m in w:
        s=SIDE[m%8]
        if not out or out[-1][0]!=s:out.append((s,[]))
        out[-1][1].append(m)
    return out

def action(w):
    return reduce(step,(moves[m] for m in w),identity)

def main():
    dist=[]
    for fs in (A,B):
        d={identity:0};layer=[identity]
        for k in range(1,5):
            nxt=[]
            for p in layer:
                for f in fs:
                    for m in (f,f+8):
                        q=step(p,moves[m])
                        if q not in d:d[q]=k;nxt.append(q)
            layer=nxt
        dist.append(d)
    best=[{identity:(0,0,(),())} for _ in CONFIG]
    layer=[(identity,())]
    for _ in range(4):
        nxt=[]
        for p,w in layer:
            for m,q in enumerate(moves):
                v=w+(m,);x=step(p,q);nxt.append((x,v))
                ls=tuple(len(r) for _,r in runs(v))
                rank=(len(v),len(ls),ls,v)
                for j,(L,M) in enumerate(CONFIG):
                    if sum(max(0,d-L) for d in ls)<=M and (x not in best[j] or rank<best[j][x]):
                        best[j][x]=rank
        layer=nxt
    results=[]
    for (L,M),table in zip(CONFIG,best):
        checks=0
        for _,_,_,w in table.values():
            rs=runs(w);ex=lambda d:max(0,d-L);l=sum(ex(len(v)) for _,v in rs)
            for s,p in rs:assert dist[s][action(p)]==len(p)
            for i in range(len(rs)-2):
                s,p=rs[i];_,q=rs[i+1];_,r=rs[i+2]
                pp,qq=action(p),action(q)
                d,e=len(p),len(r)
                for f in (A,B)[s]:
                    for m in (f,f+8):
                        if dist[s].get(step(pp,moves[m^8]),99)!=d-1:continue
                        if step(qq,moves[m])!=step(moves[m],qq):continue
                        slide=(d>=2 or i==0) and l-ex(d)-ex(e)+ex(d-1)+ex(e+1)<=M
                        survives=e>1 or i+3==len(rs) or m%8!=r[0]%8
                        assert not (slide and survives),(L,M,w,i,m,'forward')
                        checks+=1
                if i+3==len(rs) and e==1:
                    m=r[0]
                    if step(qq,moves[m])==step(moves[m],qq):
                        survives=d>=2 or i==0 or p[0]%8!=m%8
                        slide=l-ex(d)-ex(e)+ex(d+1)<=M
                        assert not (slide and survives),(L,M,w,i,m,'backward')
                        checks+=1
        results.append(dict(short_cap=L,excess_budget=M,endpoints=len(table),checks=checks))
    out=dict(depth=4,results=results,scope='Shallow labelled-action check of safe slide conditions; not a depth-23 census.')
    (ROOT/'results/global-checker-run-excess-audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
