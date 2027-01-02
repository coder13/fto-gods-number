"""Exact two-side incidence check using partitions and then restoring all color labels."""
import itertools, json
from collections import Counter,defaultdict
from pathlib import Path
data=iter([bytes(map(int,l.split())) for l in (Path(__file__).resolve().parent.parent/'upper-here/model.txt').read_text().splitlines()])
moves=[next(data) for _ in range(16)]
goals=[next(data) for _ in range(12)]
A,B,S=next(data),next(data),next(data)
sites=[list(S),sorted(set(range(36,60))-set(S))]
G=[(v[:60],v[60:]) for v in itertools.islice(data,576)]
chosen=list(data)
def act(x,p):return bytes(x[j] for j in p)
def part(x):return bytes([x.index(c) for c in x])
def rows(prefix=(),remaining=()):
    if len(prefix)==12:yield part(bytes(prefix));return
    for i,v in enumerate(remaining):
        if v:yield from rows(prefix+(i,),remaining[:i]+(v-1,)+remaining[i+1:])
    if len(remaining)<4:yield from rows(prefix+(len(remaining),),remaining+(2,))
P=list(rows());rank={p:i for i,p in enumerate(P)}
assert len(rank)==len(P)==15400
def local(p,s,t):return bytes(sites[s].index(p[i]) for i in sites[t])
def idx(z,p):return rank[part(act(z,p))]
def make():
    orbs=[]
    rankmap={}
    group=sorted(set(local(p,0,0) for p,c in G if p[sites[0][0]] in sites[0]))
    assert len(group)==24
    for r in P:
        if rank[r] in rankmap:continue
        o=sorted(set(idx(r,p) for p in group))
        for k in o:
            assert k not in rankmap
            rankmap[k]=len(orbs)
        orbs.append(o)
    assert len(rankmap)==15400 and len(orbs)==698
    return orbs,[rankmap[k] for k in range(15400)]
o0,oid0=make()
sw=next(p for p,c in G if p[sites[0][0]] in sites[1])
oid1=[oid0[idx(r,local(sw,1,0))] for r in P]
assert Counter(oid0)==Counter(oid1)
select=sorted(set(oid0[rank[part(z)]] for z in chosen))
assert len(select)==12 and all(len(o0[i])==24 for i in select)
for s,oid in enumerate([oid0,oid1]):
    sat={bytes(c[h] for h in act(x,local(p,0,s))) for p,c in G if p[sites[s][0]] in sites[0] for x in chosen}
    assert len(sat)==6912 and all(oid[rank[part(z)]] in select for z in sat)
M=[[[idx(r,local(h,s,s)) for r in P] for h in moves] for s in (0,1)]
pairs={}
for i,j in itertools.product(range(16),repeat=2):
    if i%8!=j%8:pairs.setdefault(act(moves[i],moves[j]),(i,j))
assert len(pairs)==208
def unique(oid,ms):
    near={x for x,k in enumerate(oid) if k in select}
    close=near|{m[x] for m in ms for x in near}
    hits=defaultdict(set)
    for k,(i,j) in enumerate(pairs.values()):
        for x in near:
            y=ms[i^8][ms[j^8][x]]
            if y not in close:hits[y].add(k)
    assert len(hits)==15400-len(close)==11224
    one={x:min(v) for x,v in hits.items() if len(v)==1}
    assert len(one)==1224
    return one
adj=[]
for o in o0:
    a=o[0]; depth1={a}|{m[a] for m in M[0]}
    adj.append(sorted({oid0[m[b]] for b in depth1 for m in M[0]}|{oid0[a]}))
assert all(i in adj[j] for i,r in enumerate(adj) for j in r)
def info():
    a,b=unique(oid0,M[0]),unique(oid1,M[1]);left=Counter(a.values());right=Counter(b.values())
    joint=sum(left[k]*right[k] for k in left)
    print('forced words',len(left),len(right),'in common',len(left.keys()&right.keys()),'pairs',joint,'named pairs',joint*576)
    print('forced pairs by multiplicity', Counter((left[k],right[k]) for k in range(208)))
    print('two forced routes, different words',len(a)*len(b)-joint)
    with open('input.txt','w') as f:
        print(*select,file=f)
        for o,r in zip(o0,adj):print(len(o),len(r),*r,file=f)
    Path('ids.json').write_text(json.dumps([P[o[0]].hex() for o in o0]))
if __name__=='__main__':info()
