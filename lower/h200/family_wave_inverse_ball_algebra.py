"""Count oriented inverse-ball intersections using separated site actions."""
import argparse,json,hashlib
from collections import Counter
from pathlib import Path
from time import perf_counter
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_route import A,B,B_SITES,End
from model import identity,solved,require

class Factors:
 def __init__(self,faces):
  self.end=End(faces);e=self.end
  self.C=e.core;self.T=e.trit
  self.ic=[inv(p) for p in self.C];self.it=[inv(p) for p in self.T]
  self.ts=set(range(24,36))|{i for f in faces for i in range(36+3*f,39+3*f)}
  self.cs=set(identity)-self.ts
  require(all(all(p[i]==i for i in self.ts) for p in self.C) and
          all(all(p[i]==i for i in self.cs) for p in self.T),'disjoint factors')
  self.cv={mul(solved,p)[:24]:i for i,p in enumerate(self.C)}
  self.tv={mul(solved,p)[24:36]:i for i,p in enumerate(self.T)}
  self.sc=[mul(solved,p) for p in self.ic];self.st=[mul(solved,p) for p in self.it]
  self.tc=[mul(solved,p) for p in self.C];self.tt=[mul(solved,p) for p in self.T]
 def rank(self,x):
  c=self.cv.get(x[:24]);t=self.tv.get(x[24:36])
  if c is None or t is None:return None
  return 81*c+t if mul(self.tc[c],self.T[t])==x else None

def full_count(src,dst,h):
 # Count solved*src* h in solved*dst. The source and target can use
 # different checkerboard sides. Corners determine c', edges determine t'.
 same_c=[];same_t=[];ct=[];tc=[]
 for j in range(36,60):
  source_c=h[j] in src.cs;target_c=j in dst.cs
  if source_c and target_c:same_c.append(j)
  elif not source_c and not target_c:same_t.append(j)
  elif source_c:ct.append(j)
  else:tc.append(j)
 counts=Counter();examples={}
 for c,x in enumerate(src.sc):
  corner=bytes(x[h[j]] for j in range(24));cp=dst.cv.get(corner)
  if cp is None or any(x[h[j]]!=dst.tc[cp][j] for j in same_c):continue
  sig=bytes([x[h[j]] for j in ct]+[dst.tc[cp][j] for j in tc])
  counts[sig]+=1;examples.setdefault(sig,c)
 total=0;witness=None
 for t,x in enumerate(src.st):
  edge=bytes(x[h[j]] for j in range(24,36));tp=dst.tv.get(edge)
  if tp is None or any(x[h[j]]!=dst.tt[tp][j] for j in same_t):continue
  sig=bytes([dst.tt[tp][j] for j in ct]+[x[h[j]] for j in tc])
  total+=counts[sig]
  if counts[sig] and witness is None:witness=(examples[sig],t)
 return total,witness

def ball_count(src,dst,h):
 total,w=full_count(src,dst,h);full=total
 far=[i for i,d in enumerate(src.end.depth) if d>10]
 require(len(far)==32,'source misses')
 for i in far:
  p=mul(src.ic[i//81],src.it[i%81]);rank=dst.rank(mul(mul(solved,p),h))
  if rank is not None:total-=1
 far=[i for i,d in enumerate(dst.end.depth) if d>10]
 for i in far:
  p=mul(dst.ic[i//81],dst.it[i%81]);rank=src.rank(mul(mul(solved,p),inv(h)))
  if rank is not None and src.end.depth[rank]<=10:total-=1
 return total,full,w

def main():
 p=argparse.ArgumentParser()
 p.add_argument('provenance',type=Path);p.add_argument('output',type=Path)
 p.add_argument('--direct',action='store_true')
 a=p.parse_args();start=perf_counter();data=json.loads(a.provenance.read_text())
 words=[[int(c,16) for c in w] for w in data['words']]
 from model import play
 W=[play(identity,w) for w in words];g=Factors(A);out=[]
 for i in range(len(W)):
  for j in range(i,len(W)):
   h=mul(inv(W[i]),W[j]);n,full,_=ball_count(g,g,h)
   if i==j:require(n==933088,'self')
   out.append(dict(i=i,j=j,intersection=n,unrestricted_intersection=full))
 if a.direct:
  i,j=0,1;h=mul(inv(W[i]),W[j]);n=0
  for k,d in enumerate(g.end.depth):
   if d>10:continue
   y=mul(mul(g.sc[k//81],g.it[k%81]),h)
   rank=g.rank(y)
   n+=rank is not None and g.end.depth[rank]<=10
  require(n==out[1]['intersection'],'direct intersection')
 result=dict(pairs=out,seconds=perf_counter()-start,direct_control=a.direct,
             scope='Raw oriented intersections of A inverse balls. Does not count symmetry-lifted intersections.',
             provenance_sha256=hashlib.sha256(a.provenance.read_bytes()).hexdigest())
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
