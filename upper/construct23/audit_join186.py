"""Replay rebuilt wave186 endpoints and compare with the frozen draw-55 block."""
import hashlib,json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'lower/h200'))
from model import solved,identity,step,play,undo,frames
from extend23 import check
from global_checker_route import factor

A=(0,1,2,5); B=(3,4,6,7)
bf=B+tuple(b+8 for b in B)
ai=[36+3*f+i for f in A for i in range(3)]
bi=[45,46,47,48,49,50,54,55,56,57,58,59]
zone=list(range(24,36))+bi
support=set(zone)
K,_=factor(bf,set(identity)-support)
T,_=factor(bf,support)
assert len(K)==11520 and len(T)==81
vis={step(solved,p)[:24]:i for i,p in enumerate(K)}
assert len(vis)==len(K)
assert all(all(p[i]==i for i in zone) for p in K)
def inv(p):return bytes(p.index(i) for i in range(len(p)))
ki=[inv(p) for p in K]
def cut(x):return bytes(x[i] for i in zone)
def key(x):
 n=0
 for v in ai:n=n*4+A.index(x[v]-36)
 return n
def normalize(x):
 k=vis[x[:24]]
 n=step(x,ki[k])
 assert n[:24]==solved[:24] and cut(n)==cut(x)
 return n,k
def reduce(w):
 out=[]
 for m in w:
  f=m%8; v=1 if m<8 else 2
  if out and out[-1][0]==f:
   v=(v+out.pop()[1])%3
  if v:out.append((f,v))
 return [f if v==1 else f+8 for f,v in out]
def fmt(w):return ''.join(format(m,'x') for m in w)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
data=here/'deep4-data/wave186-join-receipts.json'
rows=json.loads(data.read_text())
y=bytes.fromhex(next(l.split()[2] for l in (here/'deep4-data/hole-draw55.tsv').read_text().splitlines() if l.split()[0]=='55'))
def cutact(y,t):
 index={v:i for i,v in enumerate(zone)}
 return bytes(y[index[t[i]]] for i in zone)
assert all({t[i] for i in zone}==support for t in T)
yc={cutact(y,t) for t in T}
assert len(yc)==81
results=[]
for r in rows:
 x=bytes.fromhex(r['state']); w=[int(c,16) for c in r['word']]
 assert len(x)==60 and len(w)==r['length'] and play(solved,w)==x
 red=reduce(w)
 assert play(solved,red)==x and play(x,undo(red))==solved
 assert check(x,undo(w))==solved and check(x,undo(red))==solved
 n,k=normalize(x); nk=key(n)
 assert nk==r['normalized_key']
 assert cut(x) in yc
 t=next(i for i,p in enumerate(T) if cutact(y,p)==cut(x))
 # Both key and cut refer to the same B-action orbit after independent
 # correction of corner and trit factors. K and T commute on disjoint sites.
 aligned=step(n,inv(T[t]))
 assert cut(aligned)==y and aligned[:24]==solved[:24]
 alignedkey=key(aligned)
 results.append(dict(word=fmt(w),reduced_word=fmt(red),length=len(w),
   reduced_length=len(red),state=x.hex(),goal_frame=0,
   corner_action_index=k,trit_action_index=t,reported_key=nk,
   aligned_key=alignedkey,aligned_state=aligned.hex(),
   same_as_prior_891279=alignedkey==891279,
   native_and_geometric_replay=True))
assert len({r['state'] for r in results})==len(results)
assert len({r['aligned_key'] for r in results})==len(results)
# Compare normalized B blocks against the frozen complete-block headers.
# The archive format separates headers (decimal key, <=8 digits) from
# physical word rows (9–18 hex digits). This is not a full partial-bank scan.
wroot=Path('data/experiments/month')
ordinary=wroot/'wave185/both/ordinary.tsv'
draws={int(v[0]) for l in ordinary.read_text().splitlines()
       for v in [l.split()] if bytes.fromhex(v[2]) in yc}
archives=[(wroot/'wave185/both/combined.cert',draws),
          (wroot/'wave186/proof/combined.cert',{55})]
comparisons=[]
for path,ids in archives:
 hits=[]; headers=0
 with path.open() as f:
  for l in f:
   v=l.split()
   assert len(v)==2
   if len(v[1])<9:
    draw,k=map(int,v); headers+=1
    if draw in ids and k in {r['aligned_key'] for r in results}:
     hits.append([draw,k])
 comparisons.append(dict(archive=str(path),sha256=digest(path),
                         headers=headers,matching_draws=sorted(ids),matching_keys=hits))
out=dict(source_sha256=digest(data),prior_complete_block_comparisons=comparisons,scope='Two exact physical witnesses. Compared with named wave185 and wave186 complete-block headers only; no global novelty or full-block claim.',
         prior_key=891279,cut_orbit_size=len(yc),receipts=results)
print(json.dumps(out,indent=2))
