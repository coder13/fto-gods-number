"""Check capped-slide normalization on all labelled depth-four endpoints."""
import json
from functools import reduce
from pathlib import Path
from global_checker_route import A,B
from model import identity,moves,step
ROOT=Path(__file__).resolve().parent

def main():
    board={f:s for s,fs in enumerate((A,B)) for f in fs}
    dist=[]
    for fs in (A,B):
        d={identity:0};layer=[identity]
        for k in range(1,5):
            nxt=[]
            for p in layer:
                for m in (v for f in fs for v in (f,f+8)):
                    q=step(p,moves[m])
                    if q not in d:d[q]=k;nxt.append(q)
            layer=nxt
        dist.append(d)
    best={identity:(0,0,(),())};layer=[(identity,())]
    for depth in range(1,5):
        nxt=[]
        for p,w in layer:
            for m,q in enumerate(moves):
                v=step(p,q);word=w+(m,);lengths=[];prev=None
                for u in word:
                    s=board[u%8]
                    if s!=prev:lengths.append(0)
                    lengths[-1]+=1;prev=s
                key=(depth,len(lengths),tuple(lengths),word)
                if v not in best or key<best[v]:best[v]=key
                nxt.append((v,word))
        layer=nxt
    checks=0
    for _,(_,_,_,w) in best.items():
        runs=[]
        for m in w:
            s=board[m%8]
            if not runs or runs[-1][0]!=s:runs.append((s,[]))
            runs[-1][1].append(m)
        for i in range(len(runs)-2):
            s,p=runs[i];_,q=runs[i+1];_,r=runs[i+2]
            if len(p)<2 or len(r)>=7:continue
            pp=reduce(step,(moves[m] for m in p),identity)
            qq=reduce(step,(moves[m] for m in q),identity)
            for m in (v for f in (A,B)[s] for v in (f,f+8)):
                if dist[s].get(step(pp,moves[m^8]),99)!=len(p)-1:continue
                if len(r)==1 and i+3<len(runs) and m%8==r[0]%8:continue
                assert step(qq,moves[m])!=step(moves[m],qq),(w,i,m)
                checks+=1
    res=dict(depth=4,labelled_endpoints=len(best),eligible_descent_checks=checks,
        scope='Shallow check of shortest/fewest-runs/lex run-length normalization.')
    (ROOT/'results/global-checker-short-slide-audit.json').write_text(json.dumps(res,indent=2)+'\n')
    print(res)
if __name__=='__main__':main()
