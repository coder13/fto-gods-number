"""Bound all twelve-turn source fragments on every fixed palette line."""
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
start=time.perf_counter()
data=b''.join(moves)+allow+b''.join(colors)+solved
rows=[list(map(int,l.split())) for l in subprocess.check_output([sys.argv[1]],input=data).splitlines()]
assert [a[:2] for a in rows]==[[i,6295329] for i in range(3)]
bound=math.isqrt(12*rows[2][3]*rows[1][3])
def bins(row,m):
    return [[a,b*m] for a,b in zip(row[5::2],row[6::2])]
A,B=bins(rows[1],1),bins(rows[2],12)
assert all(sum(a*b for a,b in bins(r,1))==r[1] and sum(a*a*b for a,b in bins(r,1))==r[3] for r in rows)
cap=0
while A and B:
    n=min(A[-1][1],B[-1][1]);cap+=n*A[-1][0]*B[-1][0]
    for h in A,B:
        h[-1][1]-=n
        if not h[-1][1]:h.pop()
assert cap<=bound
N=11520*369600
print(json.dumps(dict(rows=[r[:5] for r in rows],cauchy=bound,cap12=cap,minimum=(N+cap-1)//cap,seconds=time.perf_counter()-start),indent=2))
