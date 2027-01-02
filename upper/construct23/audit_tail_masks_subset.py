"""Audit tail-mask coordinates with explicit physical words, without generating masks."""
import hashlib,json,sys
from collections import defaultdict
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'lower/h200'))
from model import solved,identity,moves,step,play,undo,frames
from extend23 import check
from global_checker_route import factor
W=Path('data/experiments/month')
A=(0,1,2,5); B=(3,4,6,7); bf=B+tuple(b+8 for b in B)
zone=list(range(24,36))+[45,46,47,48,49,50,54,55,56,57,58,59]
ai=[36+3*f+i for f in A for i in range(3)]
K,_=factor(bf,set(identity)-set(zone))
T=[]
for t in range(81):
 p=play(identity,[b for j,b in enumerate(B) for _ in range(t//3**j%3)])
 T.append(bytes(p[i] if i in zone else i for i in identity))
ki={p:i for i,p in enumerate(K)}
visible={step(solved,p)[:24]:i for i,p in enumerate(K)}
ti={p[24:36]:i for i,p in enumerate(T)}
assert len(ki)==len(visible)==11520 and len(ti)==81
assert all(all(p[i]==i for i in zone) for p in K)
assert all(all(p[i]==i for i in set(identity)-set(zone)) for p in T)
def inv(p):return bytes(p.index(i) for i in identity)
def mul(i,j):return ki[step(K[i],K[j])]
# The implementation in tail-mask uses the labelled corner permutation, not
# solved colors, to multiply. Compare it to full 60-site permutation products.
idcorner={p[:24]:i for i,p in enumerate(K)}
def implementation(i,j):
 return idcorner[K[j][:24].translate(K[i][:24]+bytes(232))]
def cut(x):return bytes(x[i] for i in zone)
def key(x):
 n=0
 for i in ai:n=4*n+A.index(x[i]-36)
 return n
raw=(W/'pair.in').read_bytes()
cost=[raw[12+36*11520+11532*t+12:12+36*11520+11532*(t+1)] for t in range(81)]
assert all(len(row)==11520 for row in cost) and cost[0][0]==0
def price(p):return cost[ti[p[24:36]]][ki[bytes(p[i] if i not in zone else i for i in identity)]]
def recover(p):
 d=price(p);rev=[]
 while d:
  for m in bf:
   q=step(p,moves[m^8])
   if price(q)==d-1:
    rev.append(m);p=q;d-=1;break
  else:raise AssertionError('missing predecessor')
 assert p==identity
 return list(reversed(rev))
bank=W/'wave186/tail-arms-receipts.json'
blob=bank.read_bytes();rs=json.loads(blob)
y=bytes.fromhex(next(l.split()[2] for l in (here/'deep4-data/hole-draw55.tsv').read_text().splitlines() if l.split()[0]=='55'))
bykey=defaultdict(list)
for tag,r in rs.items():bykey[r['key']].append((tag,r))
def rank(item):return hashlib.sha256(item[0].encode()).digest()
def head(item):
 tag,r=item;x=bytes.fromhex(tag.split('|')[1]);w=[int(c,16) for c in r['word']]
 assert play(frames[r['frame']],w)==x and cut(x)==y
 c=visible[x[:24]];n=step(x,inv(K[c]))
 assert key(n)==r['key'] and cut(n)==y
 return x,w,c,n

# Select small cross-arm key groups with tight residual budgets. No full
# per-key mask generation is performed.
groups=[(k,v) for k,v in bykey.items() if 2<=len(v)<=4
        and len({r['source'] for _,r in v})==2
        and all(len(r['word'])>=21 for _,r in v)]
groups.sort(key=lambda kv:hashlib.sha256(str(kv[0]).encode()).digest())
assert len(groups)>=3
chosen=groups[:3]
longs=[(k,v) for k,v in bykey.items() if all(len(r['word'])==23 for _,r in v)]
assert longs
chosen.append(min(longs,key=lambda kv:hashlib.sha256(str(kv[0]).encode()).digest()))
# Both arms actually retained the same physical head. Restrict this case
# to those two heads to exercise exact overlap accounting.
same=[]
for k,items in bykey.items():
 bystate=defaultdict(list)
 for item in items:bystate[item[0].split('|')[1]].append(item)
 for state,pair in bystate.items():
  if len(pair)==2 and all(len(r['word'])>=21 for _,r in pair):
   same.append((k,pair))
assert same
chosen.append(min(same,key=lambda kv:hashlib.sha256(str(kv[0]).encode()).digest()))
allowed={r:[(k,t) for t,row in enumerate(cost) for k,d in enumerate(row) if d<=r]
         for r in range(3)}
reports=[]
for keyval,items in chosen:
 masks=[set(),set()];physical=[set(),set()];anchor=None
 for tag,r in items:
  x=bytes.fromhex(tag.split('|')[1]);w=[int(c,16) for c in r['word']]
  assert play(frames[r['frame']],w)==x and cut(x)==y
  c=visible[x[:24]];n=step(x,inv(K[c]))
  assert key(n)==keyval
  if anchor is None:anchor=n
  assert n==anchor
  arm=int(r['source']=='charged')
  trcut={cut(step(n,t)):i for i,t in enumerate(T)}
  assert len(trcut)==81
  for k,t in allowed[23-len(w)]:
   predicted=implementation(c,k)*81+t
   # Apply the full labelled 60-site permutation, then recover coordinates
   # from the resulting physical state. No corner lookup is used to apply it.
   dest=step(x,step(K[k],T[t]))
   actual=visible[dest[:24]]*81+trcut[cut(dest)]
   assert actual==predicted
   assert dest==step(n,step(K[actual//81],T[actual%81]))
   masks[arm].add(predicted);physical[arm].add(dest)
 assert len(masks[0]|masks[1])==len(physical[0]|physical[1])
 assert len(masks[0]&masks[1])==len(physical[0]&physical[1])
 reports.append(dict(key=keyval,heads=len(items),head_lengths=[len(r['word']) for _,r in items],
   baseline=len(masks[0]),charged=len(masks[1]),overlap=len(masks[0]&masks[1]),
   fresh=len(masks[1]-masks[0]),union=len(masks[0]|masks[1])))
print(json.dumps(dict(bank_sha256=hashlib.sha256(blob).hexdigest(),samples=reports,
 scope='Independent full-permutation coordinate comparison for selected keys. Last case uses only the two actually shared physical heads.'),indent=2))
