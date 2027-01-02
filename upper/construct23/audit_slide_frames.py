"""Deterministic stratified endpoint audit of the frozen frame-wide slide bank."""
import hashlib,json,sys
from collections import defaultdict,Counter
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'lower/h200'))
from model import solved,identity,step,play,undo,frames
from extend23 import check
from global_checker_route import factor
W=Path('data/experiments/month/wave186')
bank=W/'slide-frames-receipts.json'
raw=bank.read_bytes()
records=json.loads(raw)
A=(0,1,2,5); B=(3,4,6,7)
zone=list(range(24,36))+[45,46,47,48,49,50,54,55,56,57,58,59]
ai=[36+3*f+i for f in A for i in range(3)]
K,_=factor(B+tuple(b+8 for b in B),set(identity)-set(zone))
vis={step(solved,p)[:24]:i for i,p in enumerate(K)}
assert len(vis)==11520 and all(all(p[i]==i for i in zone) for p in K)
def inv(p):return bytes(p.index(i) for i in range(len(p)))
ki=[inv(p) for p in K]
def cut(x):return bytes(x[i] for i in zone)
y=bytes.fromhex(next(l.split()[2] for l in (here/'deep4-data/hole-draw55.tsv').read_text().splitlines() if l.split()[0]=='55'))
def key(x):
 k=0
 for i in ai:k=4*k+A.index(x[i]-36)
 return k
def reduce(w):
 out=[]
 for m in w:
  f=m%8; d=1 if m<8 else 2
  if out and out[-1][0]==f:d=(d+out.pop()[1])%3
  if d:out.append((f,d))
 return [f if d==1 else f+8 for f,d in out]
def fmt(w):return ''.join(format(m,'x') for m in w)
def rank(s):return hashlib.sha256(b'fto-slide-audit-v1'+bytes.fromhex(s)).digest()
strata=defaultdict(list); keys=defaultdict(list)
for s,r in records.items():
 strata[(r['frame'],r['source'])].append(s)
 keys[r['key']].append(s)
assert set(strata)=={(i,a) for i in range(12) for a in ('unchanged','charged')}
selected={min(v,key=rank):['frame-arm'] for v in strata.values()}
# Same normalized key, with receipts from both arms. These need not be
# identical physical states.
collision=[(k,v) for k,v in keys.items() if len({records[s]['source'] for s in v})==2]
for k,v in sorted(collision,key=lambda kv:hashlib.sha256(str(kv[0]).encode()).digest())[:8]:
 for arm in ('unchanged','charged'):
  s=min((s for s in v if records[s]['source']==arm),key=rank)
  selected.setdefault(s,[]).append('cross-arm-key-collision')
# A full physical path starting with face 0 also has a charged-arm
# representation at the same frame, by splitting off its first turn.
# This proves a path collision, without asserting both words were retained
# by the bank's generation schedule.
split_collisions=[s for s,r in records.items()
                  if r['source']=='unchanged' and r['word'].startswith('0')]
for s in sorted(split_collisions,key=rank)[:6]:
 selected.setdefault(s,[]).append('physical-two-arm-split')
known=json.loads((here/'deep4-data/wave186-join-receipts.json').read_text())
known_checks=[]
for r in known:
 s=r['state']
 if s in records:
  selected.setdefault(s,[]).append('known-join')
  known_checks.append(dict(state=s,known_key=r['normalized_key'],bank_key=records[s]['key']))
results=[]
for s,why in sorted(selected.items(),key=lambda kv:rank(kv[0])):
 r=records[s];x=bytes.fromhex(s);w=[int(c,16) for c in r['word']]
 frame=r['frame'];assert len(x)==60 and 0<=frame<12 and len(w)<=23
 if r['source']=='charged':assert w and w[0]==0
 assert play(frames[frame],w)==x
 red=reduce(w)
 assert play(frames[frame],red)==x
 assert check(x,undo(w))==frames[frame] and check(x,undo(red))==frames[frame]
 k=vis[x[:24]];n=step(x,ki[k]);nk=key(n)
 assert n[:24]==solved[:24] and cut(n)==y and nk==r['key']
 assert step(n,K[k])==x
 if 'physical-two-arm-split' in why:
  assert play(play(frames[frame],[0]),w[1:])==x
  assert play(play(frames[frame],[0]),reduce(w[1:]))==x
 results.append(dict(state=s,source=r['source'],frame=frame,key=nk,corner_action=k,
  word=fmt(w),reduced=fmt(red),head_cost=len(w),reduced_cost=len(red),
  reasons=why,physical_replay=True,full_B_membership=True))
print(json.dumps(dict(bank_sha256=hashlib.sha256(raw).hexdigest(),states=len(records),
 strata={f'{i}:{a}':len(v) for (i,a),v in sorted(strata.items())},
 cross_arm_key_collision_count=len(collision),physical_split_collision_count=len(split_collisions),known_join_checks=known_checks,
 sample_count=len(results),sample=results,
 scope='Deterministic sample only. Cross-arm key collisions are not necessarily identical physical states. Bank stores one selected arm per physical state.'),indent=2))
