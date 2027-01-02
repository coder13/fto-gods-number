"""Classify the saved 21-turn words. This classifies witnesses only."""
import os,json,sys,gzip
from pathlib import Path
from collections import Counter
from functools import lru_cache
from itertools import groupby
here=Path(__file__).resolve().parent
H=Path(os.getenv('FTO_H200',str(Path(__file__).resolve().parents[3]/'lower/h200')))
sys.path.insert(0,str(H))
from global_checker_route import A,B,End
from model import group_actions,identity,step,play,undo
ends=[End(A),End(B)]
tr=[{p[24:36]:i for i,p in enumerate(e.trit)} for e in ends]
@lru_cache(None)
def priced(s,w):
    p=play(identity,w)
    i=81*ends[s].corner[p[:24]]+tr[s][p[24:36]]
    v=tuple(ends[s].path(i))
    assert play(identity,v)==p and len(v)<=len(w)
    return v
def norm(w):
    stack=[]
    for s,raw in groupby(w,key=lambda m:int(m%8 in B)):
        v=tuple(raw)
        if stack and stack[-1][0]==s:v=stack.pop()[1]+v
        v=priced(s,v)
        if v:stack.append((s,v))
    return [len(v) for _,v in stack]
old=set()
for path in ('A-selected-96.tsv','B-selected-positive.tsv'):
    for l in (here/path).read_text().splitlines():
        x=bytes.fromhex(l.split()[-2])
        old.update(step(c,step(x,p)) for p,c in group_actions())
counts=Counter();lengths=Counter();n=0;overlap=0;profiles=Counter();sel=Counter()
for l in gzip.open(here/'center-coverage.tsv.gz','rt'):
    k,j,x,w=l.split()
    if k!='new5_21':continue
    n+=1
    if bytes.fromhex(x) in old:overlap+=1
    ds=norm(undo([int(v,16) for v in w]))
    counts[len(ds)]+=1
    lengths[sum(ds)]+=1
    if len(ds)>=8 and sum(ds[:-1])>=17 and ds[-1]<=4:
        sel[int(j)]+=1;profiles[tuple(ds)]+=1
print('selected',n,'overlap A/B controls under symmetry',overlap,'normalized costs',dict(lengths))
print('runs',dict(sorted(counts.items())))
print('priced >=8 runs, >=17 head, <=4 tail',sum(sel.values()),'slices',len(sel),'profiles',len(profiles))
print('per slice',[sel[i] for i in range(24)])
