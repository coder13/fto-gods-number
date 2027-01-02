"""Bound all thirteen-turn source fragments on every fixed palette line."""
import json,sys,subprocess,math,time
from model import solved,moves,allow,frames
assert __debug__
colors=[bytes(60)]*60
group=set()
for f in frames:
    c=bytearray(range(60))
    for i,j in zip(solved,f):c[i]=j
    assert bytes(c[i] for i in solved)==f
    group.add(bytes(c))
    colors[c.index(24)]=bytes(c)
assert len(group)==12 and all(c.translate(d+bytes(196)) in group for c in group for d in group)
assert all(c[i]==24 for i,c in enumerate(colors) if 24<=i<36)
assert sorted(set(solved[i] for i in (*range(45,51),*range(54,60))))==[39,40,42,43]
assert 12**11*4**12<2**64
from model import parity
for p in list(moves)+list(group):
    assert sorted(p[24:36])==list(range(24,36)) and parity(p[24:36])==0
    assert set(p[45:51]+p[54:])==set(range(45,51))|set(range(54,60)) if p in moves else {p[j] for j in (39,40,42,43)}=={39,40,42,43}
start=time.perf_counter()
data=b''.join(moves)+allow+b''.join(colors)+solved
assert 239500800**2*63 < 2**64
I=(*range(45,51),*range(54,60))
assert all(parity(bytes(I.index(p[j]) for j in I))==0 for p in moves)
assert all(allow[i*16+j]==allow[(i%8)*16+j%8] for i in range(16) for j in range(16))
H={(m,f):[] for m in (1,2) for f in range(8)}
for row in subprocess.check_output([sys.argv[1]],input=data).splitlines():
    m,f,d,k,n=map(int,row.split())
    H[m,f].append((d,k,n*(12 if m==2 else 1)))
for m in (1,2):
    ways=[1]*16
    totals=[1]*8
    for _ in range(6):
        def legal(i,j):return allow[16*i+j if m==1 else 16*j+i]
        for f in range(8):totals[f]+=sum(ways[i]*legal(i,f) for i in range(16))
        ways=[sum(ways[i]*legal(i,j) for i in range(16)) for j in range(16)]
    for f in range(8):
        mass=sum(k*n for d,k,n in H[m,f] if d==0)
        assert mass==totals[f] if m==1 else 0<mass<=totals[f]*12
def layers(X):
    prev=0
    for h in sorted(set(k for d,k,n in X)):
        yield h-prev,[sum(n for d,k,n in X if k>=h and d==t) for t in range(8)]
        prev=h
N=11520*369600
caps=[0]*14
for f in range(8):
    a,b=[list(layers(H[m,f])) for m in (1,2)]
    for D in range(14):
        caps[D]+=2*sum(i*j*min(u[0],v[0],min(u[t]+v[max(0,D-t)] for t in range(max(0,D-7),8))) for i,u in a for j,v in b)
caps[0]+=12

# Projection-only shortlex. A move is forbidden when it could commute
# left across the current suffix to combine or improve lexicographic order.
from collections import Counter
J=(*range(24,36),*I)
comm=[]
for i in range(8):
    mask=0
    for j in range(8):
        def exchange(a,b):return all(moves[a][moves[b][v]]==moves[b][moves[a][v]] for v in J)
        assert all(exchange(i,j)==exchange(a,b) for a in (i,i+8) for b in (j,j+8))
        if i!=j and exchange(i,j):mask|=1<<j
    comm.append(mask)
counts=[1];q={0:1}
for _ in range(12):
    r=Counter()
    for mask,c in q.items():
        for i,neighbors in enumerate(comm):
            if not mask&(1<<i):
                r[(1<<i)|(neighbors&(mask|((1<<i)-1)))]+=2*c
    counts.append(counts[-1]+sum(r.values()))
    q=r
assert counts[:12]==[r[1] for r in json.load(open("results/global-checker-line-radius.json"))["projected"]]
M=239500800*369600
far={d:M-12*counts[d-1] for d in (11,12,13)}
print(json.dumps(dict(caps=caps,minimum=[(N+x-1)//x for x in caps],projected=counts,far=far,
    seconds=time.perf_counter()-start),indent=2))
