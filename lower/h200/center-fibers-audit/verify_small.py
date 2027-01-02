"""Independent bounded check of the reverse-center join convention."""
from itertools import product
m=[bytes.fromhex(l) for l in open('model.txt')]
I=bytes(range(60))
def mul(a,b):return bytes(a[i] for i in b)
def inv(p):return bytes(p.index(i) for i in range(60))
def ball(moves,d):
 out={I:0};q=[I]
 for p in q:
  if out[p]==d:continue
  for t in moves:
   z=mul(p,t)
   if z not in out:out[z]=out[p]+1;q.append(z)
 return out
for a,b in [('012589ad','3467bcef'),('3467bcef','012589ad')]:
 A=ball([m[int(c,16)] for c in a],2)
 B=ball([m[int(c,16)] for c in b],2)
 for w in ('','0','b','03','6a'):
  M=I
  for c in w:M=mul(M,m[int(c,16)])
  for target in [m[16],mul(mul(m[16],next(reversed(A))),M)]:
   for frame in m[16:]:
    direct=sum(mul(mul(mul(frame,p),M),q)[36:]==target[36:]
               for p in A for q in B)
    heads={}
    for p in A:
     key=mul(frame,p)[36:]
     heads[key]=heads.get(key,0)+1
    joined=sum(heads.get(mul(mul(target,inv(q)),inv(M))[36:],0) for q in B)
    assert direct==joined
print('center joins agree with direct products in all bounded controls')
