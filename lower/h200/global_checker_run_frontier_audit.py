"""Shallow exhaustive check of the run-sliding normalization argument."""
import json
from collections import Counter
from pathlib import Path
from global_checker_route import A,B
from model import identity,moves,step
from global_checker_interleaved_fiber import mul

ROOT=Path(__file__).resolve().parent

def main():
    board={f:s for s,fs in enumerate((A,B)) for f in fs}
    # Exact subgroup prices at the small depths used by this audit.
    dist=[]
    for fs in (A,B):
        d={identity:0};layer=[identity]
        for k in range(1,5):
            nxt=[]
            for p in layer:
                for m in [v for f in fs for v in (f,f+8)]:
                    q=step(p,moves[m])
                    if q not in d:d[q]=k;nxt.append(q)
            layer=nxt
        dist.append(d)
    # Choose shortest word, then fewest runs, then lexicographically
    # smallest vector of run lengths for each labelled endpoint.
    best={identity:(0,0,(),())}
    layer=[(identity,())]
    for depth in range(1,5):
        nxt=[]
        for p,w in layer:
            for m,q in enumerate(moves):
                v=step(p,q);word=w+(m,);nxt.append((v,word))
                lengths=[]
                for u in word:
                    if not lengths or board[prev%8]!=board[u%8]:lengths.append(0)
                    lengths[-1]+=1;prev=u
                key=(depth,len(lengths),tuple(lengths),word)
                if v not in best or key<best[v]:best[v]=key
        layer=nxt
    triples=0
    for p,(depth,n,lengths,w) in best.items():
        runs=[]
        for m in w:
            s=board[m%8]
            if not runs or runs[-1][0]!=s:runs.append((s,[]))
            runs[-1][1].append(m)
        assert len(runs)==n
        for s,word in runs:
            assert dist[s][__import__('functools').reduce(step,(moves[m] for m in word),identity)]==len(word)
        for i in range(len(runs)-2):
            s,u=runs[i];_,v=runs[i+1]
            a=__import__('functools').reduce(step,(moves[m] for m in u),identity)
            b=__import__('functools').reduce(step,(moves[m] for m in v),identity)
            for m in (m for f in (A,B)[s] for m in (f,f+8)):
                if dist[s].get(step(a,moves[m^8]),99)!=len(u)-1:continue
                assert step(b,moves[m])!=step(moves[m],b), (w,i,m)
            triples+=1
    result=dict(depth=4,labelled_endpoints=len(best),interior_triples=triples,
                subgroup_balls=[len(d) for d in dist],
                scope='Exhaustive labelled depth-four check of shortest/fewest-runs/lex normalization.')
    (ROOT/'results/global-checker-run-frontier-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
