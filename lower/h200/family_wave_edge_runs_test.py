"""Independent meet-in-the-middle membership controls for edge-run bitmaps."""
import argparse,json,random,sys
from math import factorial
from functools import cache
from pathlib import Path
from time import perf_counter
from model import require

PAD=bytes(244);ID=bytes(range(12))
def mul(a,b):return b.translate(a+PAD)
def inv(a):return bytes(a.index(i) for i in range(12))
def rank(p):
 return sum(sum(v<p[i] for v in p[i+1:])*factorial(11-i)
            for i in range(12))//2
def even(p):return sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2==0

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('inputs',type=Path);ap.add_argument('bitmaps',type=Path)
 ap.add_argument('--samples',type=int,default=64);a=ap.parse_args()
 require(sys.byteorder=='little','native bitmap endianness')
 start=perf_counter();rng=random.Random(230004)
 rows=[bytes(map(int,l.split())) for l in a.inputs.read_text().splitlines()]
 A,B,F=rows[:81],rows[81:162],rows[162:]
 require(len(F)==12 and all(even(p) for p in rows),'input')
 G=[A,B];pairs={(i,j):{mul(x,y) for x in G[i] for y in G[j]}
                  for i,j in ((0,1),(1,0))}
 singles=[set(A),set(B)]
 # For k<=4, split a product into at most two factors on each side.
 @cache
 def products(side,n):
  if n==0:return {ID}
  if n==1:return singles[side]
  if n==2:return pairs[side,side^1]
  if n==3:return {mul(x,y) for x in pairs[side,side^1] for y in G[side]}
  raise ValueError(n)
 def membership(p,k):
  n=k//2
  for side in (0,1):
   left=products(side,n);right=products(side^(n%2),k-n)
   if any(mul(inv(x),p) in right for x in left):return True
  return False
 def bit(buf,p):
  r=rank(p);return bool(buf[r//8]>>(r%8)&1)
 results=[]
 for k in range(1,7):
  fixed=(a.bitmaps/('fixed'+str(k))).read_bytes() if k<5 else None
  rotated=(a.bitmaps/('rotated'+str(k))).read_bytes()
  samples=[]
  for _ in range(a.samples if k<6 else 4):
   p=list(range(12));rng.shuffle(p)
   if not even(p):p[0],p[1]=p[1],p[0]
   samples.append(bytes(p))
   q=ID;side=rng.randrange(2)
   for j in range(k):q=mul(q,rng.choice(G[side^(j%2)]))
   samples.append(mul(rng.choice(F),q))
  positives=0
  for p in samples:
   f=membership(p,k) if fixed is not None else None
   r=any(membership(mul(inv(frame),p),k) for frame in F)
   require((fixed is None or bit(fixed,p)==f) and bit(rotated,p)==r,'independent membership')
   positives+=r
  results.append(dict(runs=k,samples=len(samples),rotated_positive=positives))
 print(json.dumps(dict(samples=results,seconds=perf_counter()-start),indent=2))
if __name__=='__main__':main()
