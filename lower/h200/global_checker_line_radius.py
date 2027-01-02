"""Exact shallow neighbourhoods of fixed edge plus fixed B palette."""
from global_checker_complete3 import body,group_actions,sites
from global_checker_target_shards import body_at
from model import moves,solved,play,undo
from operator import itemgetter
from collections import defaultdict
from time import perf_counter
from math import comb
import json
I=tuple(range(24,36))+tuple(sorted(sites))
get=itemgetter(*I)
def line(x):return bytes(get(x))
turns=[bytes(I.index(p[i]) for i in I) for p in moves]
G=[(itemgetter(*(I.index(p[i]) for i in I)),c+bytes(196)) for p,c in group_actions() if p[I[-1]] in sites]
assert len(G)==288
# Only actions taking the first output edge to 24 can realize the minimum.
by=defaultdict(list)
for (p,c),(take,col) in zip([(p,c) for p,c in group_actions() if p[I[-1]] in sites],G):
    by[p[24]-24,c.index(24)].append((take,col))
def canon(k):
    return min(bytes(f(k)).translate(c) for i,v in enumerate(k[:12]) for f,c in by[i,v])
def experiment(x):
    seen=set();front={line(x):b''};unique=set();rows=[]
    for r in range(5):
        t=perf_counter();new=set()
        for i,(k,w) in enumerate(front.items()):
            a=canon(k)
            if i<8:
                assert a==min(bytes(f(k)).translate(c) for f,c in G)
                assert line(play(x,w))==k and play(play(x,w),undo(w))==x
            if a not in unique:new.add(a)
        seen.update(front);unique.update(new)
        rows.append(dict(radius=r,raw=len(seen),orbits=len(unique),new=len(new),canonical_seconds=perf_counter()-t))
        if r==4:break
        nxt={}
        for k,w in front.items():
            tr=k+bytes(232)
            for m,p in enumerate(turns):
                y=p.translate(tr)
                if y not in seen:nxt.setdefault(y,w+bytes([m]))
        front=nxt
    return dict(source=line(x).hex(),layers=rows)
def projected_ceiling(indices):
    comm=[]
    for i,p in enumerate(moves[:8]):
        row=0
        for j,q in enumerate(moves[:8]):
            if i==j:continue
            if all(p[q[k]]==q[p[k]] for k in indices):
                assert all(moves[a][moves[b][k]]==moves[b][moves[a][k]]
                           for a in (i,i+8) for b in (j,j+8) for k in indices)
                row|=1<<j
        comm.append(row)
    counts=[1];states={0:1}
    for r in range(1,12):
        nxt=defaultdict(int)
        for ban,nwords in states.items():
            for i,c in enumerate(comm):
                if ban>>i&1:continue
                nxt[1<<i | c&(ban|((1<<i)-1))]+=2*nwords
        counts.append(counts[-1]+sum(nxt.values()))
        states=nxt
    return counts
def ceiling(r):
    # Consecutive opposite faces form one axis block. Four signed
    # singletons and four signed doubles per axis.
    return 1+sum(16*12**(b-1)*comb(b,n-b) for n in range(1,r+1) for b in range((n+1)//2,n+1))
n=153806620544
examples=[solved,body(False),solved[:24]+body_at(bytes.fromhex('181a1c191b1f211d201e2322'),873012)]
from model import parity
assert all(parity(x[24:36])==0 for x in examples)
other=tuple(range(24,36))+tuple(i for i in range(36,60) if i not in sites)
cs=projected_ceiling(I)
assert cs==projected_ceiling(other)
assert projected_ceiling(range(60))==[ceiling(i) for i in range(12)]
print(json.dumps(dict(projected=[[r,v,(n+v-1)//v] for r,v in enumerate(cs)],bounds=[[r,ceiling(r),(n+ceiling(r)-1)//ceiling(r)] for r in range(11)],examples=list(map(experiment,examples))),indent=2))
