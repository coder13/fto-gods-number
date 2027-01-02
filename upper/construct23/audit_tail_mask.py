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
out=[]
def test(item,k,t,label):
 x,w,c,n=head(item)
 assert len(w)+cost[t][k]<=23
 prod=implementation(c,k)
 assert prod==mul(c,k)
 tail=recover(step(K[k],T[t]))
 assert len(tail)==cost[t][k] and play(identity,tail)==step(K[k],T[t])
 dest=play(x,tail)
 expected=step(n,step(K[prod],T[t]))
 assert dest==expected and check(dest,undo(w+tail))==frames[item[1]['frame']]
 out.append(dict(case=label,key=item[1]['key'],frame=item[1]['frame'],
   head=item[1]['word'],head_cost=len(w),head_corner=c,tail_corner=k,tail_trit=t,
   tail=''.join(format(m,'x') for m in tail),tail_cost=len(tail),
   result_corner=prod,mask_index=prod*81+t,destination=dest.hex()))
# Nonzero terminal trit and noncommuting corner factors expose both axes/order.
tails=[(k,t) for t in range(1,81) for k in range(11520) if cost[t][k]<=5]
tails.sort(key=lambda kt:(cost[kt[1]][kt[0]],kt))
for arm in ('unchanged','charged'):
 for frame in (0,3,7,10):
  choices=sorted(((tag,r) for tag,r in rs.items() if r['source']==arm and r['frame']==frame
                  and len(r['word'])<=18),key=rank)
  done=False
  for item in choices:
   _,w,c,_=head(item)
   for k,t in tails:
    if len(w)+cost[t][k]<=23 and mul(c,k)!=mul(k,c):
     test(item,k,t,'nonzero-trit/noncommuting');done=True;break
   if done:break
  assert done
# Two different heads that reach exactly the same physical destination.
found=False
for keyval,items in sorted(bykey.items()):
 if len(items)<2:continue
 items=sorted(items,key=rank)[:12]
 for a in items:
  xa,wa,ca,na=head(a)
  if len(wa)>20:continue
  for b in items:
   if a==b:continue
   xb,wb,cb,nb=head(b)
   if ca==cb or na!=nb:continue
   k=ki[step(inv(K[cb]),K[ca])]
   if len(wb)+cost[0][k]>23:continue
   test(a,0,0,'collision-first')
   test(b,k,0,'collision-second')
   assert out[-1]['destination']==out[-2]['destination']
   found=True;break
  if found:break
 if found:break
assert found
longhead=min(((tag,r) for tag,r in rs.items() if len(r['word'])==23),key=rank)
test(longhead,0,0,'length-23/identity-tail')
print(json.dumps(dict(bank_sha256=hashlib.sha256(blob).hexdigest(),
 cost_sha256=hashlib.sha256(raw).hexdigest(),sample=out,
 scope='Physical word replay for selected tails and one collision, not a census of mask output.'),indent=2))
