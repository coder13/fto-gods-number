"""Count incidence of fixed 13-turn probe orbits by canonical palette line."""
from collections import Counter, defaultdict
from operator import itemgetter
from pathlib import Path
from hashlib import sha256
from time import perf_counter
from model import group_actions,step,frames,moves
from extend23 import rename
import sys,json
start=perf_counter()
src=Path(sys.argv[1])
ref=json.loads(Path('results/global-checker-line-intersection.json').read_text())
assert __debug__ and sha256(src.read_bytes()).hexdigest()==ref['results_sha256']
free=(*range(24),*range(36,45),51,52,53)
fixed=tuple(i for i in range(60) if i not in free)
ops=[];by=defaultdict(list);orbits=[set(),set()]
for p,c in group_actions():
    if p[36] not in free:continue
    assert set(p[j] for j in free)==set(free)
    turn=rename(p,range(16))
    assert all(step(c,step(f,p)) in frames for f in frames)
    assert all(step(moves[i],p)==step(p,moves[turn[i]]) for i in range(16))
    for orbit,x in zip(orbits,ref['probes']):
        a=bytes.fromhex(x)
        orbit.add(bytes(c[a[free.index(p[j])]] for j in free))
    op=(itemgetter(*(fixed.index(p[j]) for j in fixed)),c+bytes(196))
    ops.append(op)
    by[fixed.index(p[24]),c.index(24)].append(op)
assert len(ops)==288 and orbits[0].isdisjoint(orbits[1])
sizes=list(map(len,orbits))
hist=defaultdict(Counter);stabs={}
with src.open() as f:
    for n,l in enumerate(f):
        key,w=l.split()
        if len(key)==1:
            i=int(key);assert w==ref['probes'][i]
            continue
        k=bytes.fromhex(key)
        images=[bytes(g(k)).translate(c) for j,v in enumerate(k[:12]) for g,c in by[j,v]]
        low=min(images);h=images.count(low)
        assert len(images)==24 and low[0]==24
        if n%4096==1:
            brute=[bytes(g(k)).translate(c) for g,c in ops]
            assert low==min(brute) and h==brute.count(low)
        assert stabs.setdefault(low,h)==h
        hist[low][i]+=1
dist=Counter();sample={};rawmass=0
for k,counts in hist.items():
    h=stabs[k];rawmass+=288//h
    hits=[]
    for i,s in enumerate(sizes):
        numerator=counts[i]*s*h
        assert numerator%288==0 and numerator<=s*288
        hits.append(numerator//288)
    dist[sum(hits)]+=1
    sample[sum(hits)]=[k.hex(),h,hits]
assert sum((288//stabs[k])*(sum(counts[i]*s*stabs[k]//288 for i,s in enumerate(sizes))) for k,counts in hist.items())==sum(s*n for s,n in zip(sizes,ref['counts']))
print(json.dumps(dict(sizes=sizes,represented=len(hist),raw=rawmass,all_lines=239500800*369600,histogram=sorted(dist.items()),max_example=sample[max(dist)],min_missed=sum(sizes)-max(dist),seconds=perf_counter()-start),indent=2))
