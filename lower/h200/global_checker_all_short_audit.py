"""Check both boundary-slide conditions on shallow full labelled actions."""
from functools import reduce
from pathlib import Path
import json
from global_checker_route import A,B
from model import identity,moves,step
ROOT=Path(__file__).resolve().parent

def audit(cap,depth=4):
    side={f:s for s,fs in enumerate((A,B)) for f in fs}
    def runs(w):
        out=[]
        for m in w:
            s=side[m%8]
            if not out or out[-1][0]!=s:out.append((s,[]))
            out[-1][1].append(m)
        return out
    def action(w):return reduce(step,(moves[m] for m in w),identity)
    def rank(w):
        lens=tuple(len(v) for _,v in runs(w))
        return len(w),len(lens),lens,w
    best={identity:()};layer=[(identity,())]
    for _ in range(depth):
        nxt=[]
        for p,w in layer:
            for m,q in enumerate(moves):
                v=w+(m,)
                if any(len(r)>cap for _,r in runs(v)):continue
                x=step(p,q);nxt.append((x,v))
                if x not in best or rank(v)<rank(best[x]):best[x]=v
        layer=nxt
    dist=[]
    for fs in (A,B):
        d={identity:0};layer=[identity]
        for k in range(1,depth+1):
            nxt=[]
            for p in layer:
                for f in fs:
                    for m in (f,f+8):
                        q=step(p,moves[m])
                        if q not in d:d[q]=k;nxt.append(q)
            layer=nxt
        dist.append(d)
    checks=0
    for w in best.values():
        rs=runs(w)
        for s,p in rs:assert dist[s][action(p)]==len(p)
        for i in range(len(rs)-2):
            s,p=rs[i];_,q=rs[i+1];_,r=rs[i+2]
            pp,qq,rr=action(p),action(q),action(r)
            if (len(p)>=2 or i==0) and len(r)<cap:
                for f in (A,B)[s]:
                    for m in (f,f+8):
                        if dist[s].get(step(pp,moves[m^8]),99)!=len(p)-1:continue
                        if len(r)==1 and i+3<len(rs) and m%8==r[0]%8:continue
                        assert step(qq,moves[m])!=step(moves[m],qq)
                        checks+=1
            if i+3==len(rs) and len(r)==1 and len(p)<cap and (len(p)>=2 or i==0 or p[0]%8!=r[0]%8):
                m=r[0]
                assert step(qq,moves[m])!=step(moves[m],qq)
                checks+=1
    return dict(cap=cap,depth=depth,endpoints=len(best),checks=checks)

if __name__=='__main__':
    r=[audit(c) for c in (2,3)]
    (ROOT/'results/global-checker-all-short-audit.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r)
