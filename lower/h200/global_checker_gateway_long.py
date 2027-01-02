"""Optimistic costed supply to frozen radius-two gateway partitions.

Counts products of full subgroup elements (at their native shortest costs)
with locally normalized, boundary-absorbed middle spellings through depth twenty. It does not
count distinct full states. An upper bound below fiber size is a veto.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json, subprocess, sys
from global_checker_route import End,A,B
from global_checker_cells import TOTAL
from model import moves,solved,rotations,step
D=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/"results/gateway-lift-mask"
S=tuple(range(36,45))+(51,52,53)
si={s:i for i,s in enumerate(S)}
def partitions(s):
 if not s:yield ();return
 a=min(s)
 for b,c in combinations(sorted(s-{a}),2):
  for r in partitions(s-{a,b,c}):yield ((a,b,c),)+r
P=[tuple(sorted(sum(1<<i for i in tri) for tri in p))
   for p in partitions(set(range(12)))]
rank={p:i for i,p in enumerate(P)}
assert len(rank)==15400
def image(p,q):
 return tuple(sorted(sum(1<<q[i] for i in range(12) if t>>i&1) for t in p))
def inv(q):return tuple(q.index(i) for i in range(12))
def restrict(p):return tuple(si[p[i]] for i in S)
def label(x):
 return tuple(sorted(sum(1<<i for i,s in enumerate(S) if x[s]==c)
                     for c in set(x[s] for s in S)))
root={rank[label(step(solved,r))] for r in rotations}
assert len(root)==1
# The local normalization must use actual commuting labelled moves.
opp=(7,6,3,2,5,4,1,0)
for f,o in enumerate(opp):
 for a in (f,f+8):
  for b in (o,o+8):
   assert step(moves[a],moves[b])==step(moves[b],moves[a])
 assert step(moves[f],moves[f])==moves[f+8]
 assert step(moves[f],moves[f+8])==bytes(range(60))
qs=[restrict(m) for m in moves]
go=[[rank[image(p,inv(q))] for q in qs] for p in P]
assert all(go[go[i][j]][j^8]==i for i in range(len(P)) for j in range(16))
# Check projected transitions against literal physical replay, and the
# local-normal recurrence against direct short spellings.
from itertools import product
for i in range(128):
 x=bytearray(solved)
 for color,mask in enumerate(P[(i*113)%len(P)]):
  for j in range(12):
   if mask>>j&1:x[S[j]]=36+color
 k=rank[label(x)]
 for j,m in enumerate(moves):
  assert rank[label(step(x,m))]==go[k][j]
for d in range(1,4):
 direct=Counter()
 for word in product(range(16),repeat=d):
  if any(a%8==b%8 or (opp[b%8]==a%8 and a%8>b%8)
         for a,b in zip(word,word[1:])):continue
  k=next(iter(root))
  for m in word:k=go[k][m]
  direct[k,word[-1]%8]+=1
 # The recurrence uses totals minus forbidden final faces.
 layer=Counter()
 for m in range(16):layer[go[next(iter(root))][m],m%8]+=1
 for _ in range(1,d):
  nxt=Counter()
  for (k,f),n in layer.items():
   for m in range(16):
    g=m%8
    if f==g or (opp[g]==f and f>g):continue
    nxt[go[k][m],g]+=n
  layer=nxt
 assert layer==direct

# Project full subgroup elements, retaining their *full* shortest cost.
groups=[]
for faces in (A,B):
 h=End(faces);dist={}
 for c,core in enumerate(h.core):
  for t,trit in enumerate(h.trit):
   p=step(core,trit);q=restrict(p)
   hist=dist.setdefault(q,[0]*12)
   hist[h.depth[81*c+t]]+=1
 assert sum(sum(v) for v in dist.values())==933120
 groups.append(dist)
 del h
def decode(s):
 return tuple(sorted(sum(1<<int(c,16) for c in tri) for tri in s.split(".")))
f=D/"cover2.json";source=f.read_bytes()
targets=sorted({rank[decode(s)] for s in json.loads(source)})
assert len(targets)==262
assert sha256(source).hexdigest()=="38d4b50f87d51c914f8fd0379c2fb12e1a2f51b7b2c79f22670f84befab8db51"
lines=[" ".join(map(str,p)) for p in P]
lines+=[" ".join(map(str,p)) for p in go]+[str(next(iter(root)))]
for g in groups:
 lines.append(str(len(g)))
 lines.extend(" ".join(map(str,(*q,*h))) for q,h in g.items())
lines.append(str(len(targets))+" "+" ".join(map(str,targets)))
# The only middle normalization used is adjacent same-face reduction and
# ordering adjacent commuting opposites. Every shortest middle has such a
# representative of no greater cost.
with TemporaryDirectory() as tmp:
 exe=Path(tmp)/"supply"
 subprocess.run(["c++","-std=c++17","-O2",str(Path(__file__).with_name("global_checker_gateway_long.cpp")),"-o",str(exe)],check=True)
 out=subprocess.run([str(exe)],input=("\n".join(lines)+"\n").encode(),
                    stdout=subprocess.PIPE,check=True).stdout
rows=[]; individual={}
for line in out.decode().splitlines():
 fields=line.split();tag=fields[0]
 if tag=="D":rows.append((int(fields[1]),int(fields[2])))
 elif tag=="T":individual.setdefault(int(fields[1]),{})[int(fields[2])]=int(fields[3])
 else:raise ValueError(tag)
assert [d for d,v in rows]==list(range(21))
assert set(individual)=={14,15,16,20}
for d,values in individual.items():
 assert set(values)==set(targets) and sum(values.values())==dict(rows)[d]
fiber=12*TOTAL//15400
assert fiber*15400==12*TOTAL
required=fiber*len(targets)
report=dict(cover_sha256=sha256(source).hexdigest(),patterns=len(targets),
            full_states_required=required,
            scope="H_i W<=d H_j for i,j in {A,B}, <=21 total; locally normalized, boundary-absorbed middle",
            layers=[dict(middle=d,products_upper=12*v,ratio_upper=12*v/required)
                    for d,v in rows],
            probes=[dict(middle=d, weakest_partition=P[min(values,key=values.get)],
                         weakest_products_upper=12*min(values.values()),
                         weakest_ratio_upper=12*min(values.values())/fiber,
                         patterns_ruled_out=sum(12*v<fiber for v in values.values()))
                    for d,values in sorted(individual.items())],
            fiber_size=fiber)
print(json.dumps(report,indent=2))
