"""Cost-canonicalize the forced triple for routes with at least 12 runs."""
from collections import Counter
import json
from side_change_seams import BOARDS, closure, identity, moves, mul
from model import group_actions

def inv(p):
 q=bytearray(len(p))
 for i,j in enumerate(p):q[j]=i
 return bytes(q)
def conj(p,x):return mul(inv(p),mul(x,p))
A,B=BOARDS
G=[]
for p,_ in group_actions():
 m=[moves.index(conj(p,x)) for x in moves]
 if {m[f]%8 for f in A}==set(A):G.append(p)
assert len(G)==288
small=closure([moves[f+k] for k in (0,8) for f in B],2)
left=set(small)-{identity}; reps=[]
while left:
 b=min(left);orb={conj(p,b) for p in G}
 assert orb<=left
 left-=orb;reps.append((small[b],len(orb),b))
assert sorted((d,n) for d,n,b in reps)==[(1,8),(2,24),(2,24)]

D=closure([moves[f+k] for k in (0,8) for f in A])
assert len(D)==933120
short=[(p,d) for p,d in D.items() if 0<d<=4]
out=Counter();rows=[]
for db,n,b in sorted(reps):
 bi=inv(b);H=[]
 for h,dh in D.items():
  hconj=mul(bi,mul(h,b))
  if hconj in D:
   H.append((h,inv(hconj)))
 assert len(H)==(108 if db==1 else 2)
 if db==1:
  tiny=[(a,d) for a,d in D.items() if d<=3]
  direct={}
  for a,da in tiny:
   for c,dc in tiny:
    if da+dc>3:continue
    p=mul(a,mul(b,c))
    score=(da+dc,int(a!=identity)+int(c!=identity),a,c)
    if score<direct.get(p,(999,999,b'',b'')):direct[p]=score
  for p,score in direct.items():
   _,_,a,c=score
   assert mul(a,mul(b,c))==p
  tiny_nonempty=sum(score[1]==2 for score in direct.values())
 H=[(h,k) for h,k in H if h!=identity]
 raw=kept=0;hist=Counter()
 for a,da in short:
  for c,dc in short:
   if da+dc>5:continue
   raw+=1
   score=(da+dc,2,a,c)
   best=score
   for h,k in H:
    aa,cc=mul(a,h),mul(k,c)
    candidate=(D[aa]+D[cc],int(aa!=identity)+int(cc!=identity),aa,cc)
    if candidate<best:best=candidate
   if best==score:
    kept+=1;hist[da+db+dc]+=1
 if db==1:assert sum(v for cost,v in hist.items() if cost<=4)==tiny_nonempty
 for cost,v in hist.items():out[cost]+=n*v
 rows.append((db,n,raw,kept,dict(hist)))
assert sum(n*r for d,n,r,k,h in rows)==3530240
assert sum(out.values())==3379296
def minimum_avoiding(n):
 d={(0,0):0}
 for i in range(n):
  nxt={}
  for (a,b),v in d.items():
   for c in range(1,7):
    if i>=2 and b<=2 and a+c<=5:continue
    nxt[b,c]=min(nxt.get((b,c),999),v+c)
  d=nxt
 return min(d.values())
minima={n:minimum_avoiding(n) for n in (8,9,10,11,12)}
assert minima=={8:16,9:17,10:20,11:21,12:24}
print(json.dumps(dict(
 scope='Fixed-middle canonical triples, one orientation. Counts may collide across middle turns.',
 minimum_avoiding_short_triple=minima,
 middle_orbits=[dict(cost=d,orbit_size=n,raw_per_middle=r,canonical_per_middle=k,
                     canonical_by_cost=h) for d,n,r,k,h in rows],
 raw_per_orientation=sum(n*r for d,n,r,k,h in rows),
 canonical_per_orientation=sum(out.values()),canonical_by_cost=dict(sorted(out.items())),
 caveat='Local representation reduction only. No full-state residual test or runtime gain established.'
),indent=2,sort_keys=True))
