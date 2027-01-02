"""Costed edge-only bounds on frozen targets and sampled 11+12 reverse joins."""
import argparse,json,random,subprocess,tempfile
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from model import moves,rotations,allow,require
PAD=bytes(244);ID=bytes(range(12))
def mul(a,b):return b.translate(a+PAD)
def inv(a):return bytes(a.index(i) for i in range(12))
def edge(p):return bytes(i-24 for i in p[24:36])

def main():
 p=argparse.ArgumentParser()
 p.add_argument('bodies',type=Path);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--samples',type=int,default=8)
 p.add_argument('--engine',type=Path,required=True);a=p.parse_args()
 begin=perf_counter();rng=random.Random(230612);gs=[edge(m) for m in moves]
 faces=((0,1,2,5),(3,4,6,7));frames=[edge(r) for r in rotations];fi=[inv(f) for f in frames]
 bodies=[bytes.fromhex(l.split()[1]) for l in a.bodies.read_text().splitlines()]
 targets=sorted({bytes(i-24 for i in b[:12]) for b in bodies})
 require(len(targets)==32,'frozen edges')
 # Shortest edge cost within one checkerboard run. Each move has unit cost.
 sides=[]
 for faceset in faces:
  dist={ID:0};q=[ID]
  for x in q:
   for f in faceset:
    for m in (f,f+8):
     y=mul(x,gs[m])
     if y not in dist:dist[y]=dist[x]+1;q.append(y)
  require(len(dist)==81 and max(dist.values())==4,'side cost')
  sides.append(dist)
 @__import__('functools').cache
 def product(side,k):
  if not k:return {ID:0}
  out={}
  for x,c in sides[side].items():
   for y,d in product(side^1,k-1).items():
    z=mul(x,y);v=c+d
    if v<out.get(z,999):out[z]=v
  return out
 # Split products into ≤2 left factors and ≤3 right factors.
 queries=[sorted({mul(inv(f),t) for f in frames}) for t in targets]
 costs=[]
 for k in range(1,6):
  n=k//2;by_side=[]
  for side in (0,1):
   left=[(inv(x),c) for x,c in product(side,n).items()]
   right=product(side^(n%2),k-n)
   vals=[]
   for qs in queries:
    best=999
    for q in qs:
     for x,c in left:
      v=right.get(mul(x,q))
      if v is not None:best=min(best,c+v)
    vals.append(best)
   by_side.append(vals)
  costs.append([min(x,y) for x,y in zip(*by_side)])
 run_report={}
 for k,row in enumerate(costs,1):
  run_report[str(k)]=dict(reachable=sum(x<=23 for x in row),
   min_turn_histogram=dict(sorted(Counter(x for x in row if x<=23).items())),
   unresolved=sum(x>23 for x in row))
 print('costed run products complete',flush=True)
 cost_time=perf_counter()
 # Sample legal normal paths from each target. The native reverse search
 # measures the exact projected distance through 12, using a shared radius-6 ball.
 arrivals=[];prefix_info=[]
 for t in targets:
  for _ in range(a.samples):
   x=t;last=None;runs=0;lastside=None
   for j in range(11):
    choices=[m for m in range(16) if last is None or allow[16*last+m]]
    m=rng.choice(choices);x=mul(x,gs[m]);last=m
    side=int(m%8 in faces[1]);runs+=side!=lastside;lastside=side
   arrivals.append(x);prefix_info.append((runs,lastside))
 all_queries=targets+arrivals
 with tempfile.TemporaryDirectory() as td:
  path=Path(td)/'queries'
  rows=gs+frames
  path.write_text(''.join(' '.join(map(str,q))+'\n' for q in rows)+str(len(all_queries))+'\n'+
                  ''.join(' '.join(map(str,q))+'\n' for q in all_queries))
  out=subprocess.check_output([str(a.engine.resolve()),str(path)],text=True)
 distances=list(map(int,out.splitlines()))
 require(len(distances)==len(all_queries),'distance rows')
 target_dist=distances[:len(targets)]
 require(all(0<=v<=12 for v in target_dist),'target distance exceeds search cap')
 hist=Counter(None if v<0 else v for v in distances[len(targets):])
 unique=set(arrivals);paths=len(arrivals)
 # Exact edge-only suffix feasibility under a *restricted* run budget.
 # Reverse the suffix: solved frame -> arrival. Its last side is the first
 # side of the forward suffix, which may merge with the prefix's last side.
 def suffix_possible(x,r,lastside,limit):
  if r>limit:return False
  qs=[mul(f,x) for f in fi]
  if ID in qs:return True
  for k in range(1,limit-r+2):
   n=k//2
   for side in (0,1):
    if r+k-int((side^((k-1)%2))==lastside)>limit:continue
    left=product(side,n);right=product(side^(n%2),k-n)
    for q in qs:
     for v,c in left.items():
      d=right.get(mul(inv(v),q))
      if d is not None and c+d<=12:return True
  return False
 filtered={}
 for limit in (4,5,6):
  prefix_reject=sum(r>limit for r,_ in prefix_info)
  feasible=sum(suffix_possible(x,r,s,limit) for x,(r,s) in zip(arrivals,prefix_info))
  filtered[str(limit)]=dict(prefix_run_rejections=prefix_reject,
    edge_and_run_feasible=feasible,suffix_edge_or_turn_rejections=paths-prefix_reject-feasible)
 edge_details=[dict(edge=t.hex(),unrestricted_turns=target_dist[i],
   min_turns_by_run_limit=[None if row[i]>23 else row[i] for row in costs])
   for i,t in enumerate(targets)]
 result=dict(target_edges=len(targets),target_bodies=len(bodies),
  source_sha256=sha256(a.bodies.read_bytes()).hexdigest(),
  run_costs=run_report,per_edge=edge_details,unrestricted_target_edge_distances=dict(sorted(Counter(target_dist).items())),
  reverse_join=dict(split='11+12',sampled_normal_paths=paths,distinct_edge_arrivals=len(unique),
   edge_distance_histogram={str(k):v for k,v in sorted(hist.items(),key=lambda z:99 if z[0] is None else z[0])},
   proven_no_prune=sum(v for k,v in hist.items() if k is not None and k<=12),
   unresolved=hist[None],edge_only_rejections=0,
   prefix_run_histogram=dict(sorted(Counter(r for r,_ in prefix_info).items())),
   restricted_run_filters=filtered,
   note='Sampled normal paths, not the complete lifted reverse frontier. A missing distance is unresolved.'),
  seconds=dict(run_cost=cost_time-begin,edge_ball_and_reverse=perf_counter()-cost_time,total=perf_counter()-begin),
  scope='Edge projection only; no centre/corner or global coverage credit.')
 a.output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
