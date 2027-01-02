"""Random access for forward eight-opening receipts. No full bank traversal."""
from global_checker_rectangle_data import A,B
from model import undo,frames,play
from extend23 import check
from pathlib import Path
from functools import lru_cache
from itertools import product
from time import perf_counter
from bisect import bisect_right
import gzip,sys,json,hashlib
root=Path('results/global-reverse3')
moves=tuple(b+s for b in B for s in (0,8))
def step(t,m):
    p=3**B.index(m%8)
    return t+(((t//p+1+(m>>3))%3)-(t//p%3))*p
def split(w):
    a=[]; runs=[[]]
    for m in w:
        if m%8 in A:a.append(m);runs.append([])
        else:runs[-1].append(m)
    return tuple(a),runs
def trit(run):
    t=0
    for m in run:t=step(t,m)
    return t
@lru_cache(None)
def exact(t,b,ban):
    if not b:return int(t==0)
    return sum(exact(step(t,m^8),b-1,m%8) for m in moves if m%8!=ban)
@lru_cache(None)
def count(ts,b,ban=-1):
    if not ts:return 1
    if b<sum(sum(t//p%3!=0 for p in (1,3,9,27)) for t in ts):return 0
    return sum(k*count(ts[1:],b-i) for i in range(b+1) if (k:=exact(ts[0],i,ban)))
def branches(ts,b,ban):
    if not ts[0]:yield None,(ts[1:],b,-1)
    if b:
        for m in moves:
            if m%8!=ban:yield m,((step(ts[0],m^8),)+ts[1:],b-1,m%8)
def rank(ts,b,runs):
    z=(ts,b,-1);n=0
    for r in runs:
        for m in r+[None]:
            for v,y in branches(*z):
                if v==m:z=y;break
                n+=count(*y)
            else:raise ValueError('bad turn')
    assert not z[0]
    return n
def unrank(ts,b,n,a):
    z=(ts,b,-1);out=[]
    while z[0]:
        for v,y in branches(*z):
            k=count(*y)
            if n<k:
                z=y
                if v is not None:out.append(v)
                elif z[0]:out.append(a[len(a)-len(z[0])])
                break
            n-=k
        else:raise ValueError('bad rank')
    assert n==0
    return out
def test(name):
    count.cache_clear()
    t=perf_counter()
    src=root/name
    raw=gzip.decompress((src/'routes.tsv.gz').read_bytes())
    # Equal opening and interruption sequence share a dictionary. Include
    # observed trit patterns via all commuting shifts of the scaffold.
    from model import moves as perms
    opp={a:next(b for b in B if bytes(perms[a][i] for i in perms[b])==bytes(perms[b][i] for i in perms[a])) for a in A}
    keys=set()
    for line in raw.decode().splitlines():
        _,j,l,s=line.split();w=tuple(int(c,16) for c in s);l=int(l)
        a,r=split(w[l:])
        for sh in product(range(3),repeat=len(a)):
            ts=list(map(trit,r))
            for i,k in enumerate(sh):
                m=opp[a[i]%8]
                for _ in range(k):ts[i]=step(ts[i],m);ts[i+1]=step(ts[i+1],m^8)
            keys.add((w[:l],a,tuple(ts)))
    offsets=[];items=[];lookup={};total=0
    for p,a,ts in sorted(keys):
        b=23-len(p)-len(a);size=count(ts,b)
        if size:
            offsets.append(total);items.append((p,a,ts,b));lookup[p,a,ts]=total;total+=size
    t1=perf_counter()
    rows=[(bytes.fromhex(x),[int(c,16) for c in s]) for x,s in map(str.split,gzip.open(src/'added.tsv.gz','rt'))]
    t2=perf_counter();ids=[]
    for x,v in rows:
        w=undo(v);p=tuple(w[:8]);a,r=split(w[8:]);ts=tuple(map(trit,r))
        ids.append(lookup[p,a,ts]+rank(ts,15-len(a),r))
    width=(total.bit_length()+7)//8
    packed=b''.join(n.to_bytes(width,'little') for n in ids)
    t3=perf_counter();decoded=[]
    for pos in range(0,len(packed),width):
        n=int.from_bytes(packed[pos:pos+width],'little')
        if n>=total:raise ValueError('invalid index')
        i=bisect_right(offsets,n)-1;p,a,ts,b=items[i]
        decoded.append(undo(list(p)+unrank(ts,b,n-offsets[i],a)))
    t4=perf_counter()
    for (x,v),z in zip(rows,decoded):
        assert z==v
        check(x,z)
    return dict(bank=name,packed_sha256=hashlib.sha256(packed).hexdigest(),sha=hashlib.sha256(raw).hexdigest(),codes=total,bits=total.bit_length(),keys=len(items),rows=len(rows),setup=t1-t,encode=t3-t2,decode=t4-t3,replay=perf_counter()-t4,cache=count.cache_info().currsize)
if __name__=='__main__':
    for name in sys.argv[1:]:print(json.dumps(test(name)),flush=True)
