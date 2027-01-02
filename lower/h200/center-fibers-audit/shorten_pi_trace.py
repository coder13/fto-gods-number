"""Minimize charged runs over commuting shuffles, then reprice each run.

Distinct faces on the same checkerboard do not commute. Thus a commuting
shuffle preserves the A sequence and B sequence separately. The reachable
prefixes form a small grid with dependency constraints.
"""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import gzip
import json
import random
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,B,End
from model import identity,moves,play,step,frames
from extend23 import check


def main():
    ends=[End(A),End(B)]
    core=[{p[:24]:i for i,p in enumerate(e.core)} for e in ends]
    trit=[{p[24:36]:i for i,p in enumerate(e.trit)} for e in ends]
    side=lambda m: 0 if m%8 in A else 1
    commute={(a,b):step(moves[a],moves[b])==step(moves[b],moves[a])
             for a in range(16) for b in range(16)}
    assert all(not commute[a,b] for a in range(16) for b in range(16)
               if side(a)==side(b) and a%8!=b%8)

    def best_run(s,word):
        p=play(identity,word)
        c,t=core[s][p[:24]],trit[s][p[24:36]]
        assert step(ends[s].core[c],ends[s].trit[t])==p
        out=ends[s].path(81*c+t)
        assert len(out)<=len(word) and play(identity,out)==p
        return out

    def optimize(word):
        seq=[[],[]]
        req=[[],[]]
        for m in word:
            s=side(m)
            other=1-s
            # Number of opposite-side moves that must precede this move.
            need=max((j+1 for j,n in enumerate(seq[other]) if not commute[m,n]),default=0)
            req[s].append(need)
            seq[s].append(m)
        n,m=map(len,seq)
        req=[ [max(row[:i+1],default=0) for i in range(len(row))] for row in req]
        valid=lambda i,j: (not i or req[0][i-1]<=j) and (not j or req[1][j-1]<=i)
        assert valid(n,m)
        runs=[{(i,j):best_run(s,seq[s][i:j])
               for i in range(len(seq[s])) for j in range(i+1,len(seq[s])+1)}
              for s in range(2)]
        dist={(0,0):(0,0)}
        prev={}
        for i in range(n+1):
            for j in range(m+1):
                if (i,j) not in dist:continue
                d,b=dist[i,j]
                for s,k0,k1 in [(0,i,n),(1,j,m)]:
                    for k in range(k0+1,k1+1):
                        u=(k,j) if s==0 else (i,k)
                        if not valid(*u):continue
                        w=runs[s][k0,k]
                        score=(d+len(w),b+1)
                        if score<dist.get(u,(999,999)):
                            dist[u]=score
                            prev[u]=((i,j),w)
        out=[]
        u=(n,m)
        while u!=(0,0):
            u,w=prev[u]
            out.append(w)
        out=[m for w in reversed(out) for m in w]
        assert len(out)<=len(word) and play(identity,out)==play(identity,word)
        return out

    # Independently enumerate adjacent cross-side commuting swaps on short
    # controls. Price maximal runs in every resulting shuffle.
    from itertools import groupby
    assert commute[0,7] and side(0)!=side(7)
    assert len(optimize([0,7,8]))==1
    rng=random.Random(20270105)
    for _ in range(40):
        word=tuple(rng.randrange(16) for _ in range(6))
        seen={word}
        todo=[word]
        for w in todo:
            for i in range(len(w)-1):
                a,b=w[i:i+2]
                if side(a)==side(b) or not commute[a,b]:continue
                u=w[:i]+(b,a)+w[i+2:]
                if u not in seen:seen.add(u);todo.append(u)
        brute=min(sum(len(best_run(s,list(g))) for s,g in groupby(w,side)) for w in seen)
        assert len(optimize(word))==brute

    with gzip.open(HERE/'pi-panel-receipts.jsonl.gz','rb') as f:raw=f.read()
    src=json.loads((HERE/'pi-panel-receipts-source.json').read_text())
    assert sha256(raw).hexdigest()==src['sha256']
    receipts=[json.loads(line) for line in raw.splitlines()]
    rows=[]
    before,after=Counter(),Counter()
    for r in receipts:
        if r['status']!='verified':continue
        state=bytes.fromhex(r['state'])
        w=[int(c,16) for c in r['word']]
        assert len(w)==r['cost'] and play(state,w) in frames
        v=w
        while True:
            u=optimize(v)
            if len(u)==len(v):break
            v=u
        assert play(state,v)==play(state,w)
        check(state,v,23)
        before[len(w)]+=1
        after[len(v)]+=1
        if len(v)<len(w):
            rows.append(dict(id=r['id'],old_cost=len(w),new_cost=len(v),
                word=''.join(format(m,'x') for m in v)))
    print(json.dumps(dict(source_sha256=src['sha256'],targets=len(receipts),controls=41,
        before=dict(sorted(before.items())),after=dict(sorted(after.items())),
        improved=len(rows),improved_witnesses=rows,
        scope='Commuting-shuffle and checkerboard-run repricing only. '
              'Every new word is dual-replayed. Unknowns remain unknown. '
              'No full-state optimality claim.'),indent=2))


if __name__=='__main__':
    main()
