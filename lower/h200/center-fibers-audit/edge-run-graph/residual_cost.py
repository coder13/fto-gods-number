from collections import Counter
from pathlib import Path
import json,sys,time
HERE=Path(__file__).resolve().parent
root=HERE.parents[1]
sys.path.insert(0,str(root))
from model import identity,moves,frames,group_actions,step
p=HERE.parent/'boundary-b/cases/B03.tsv'
x=bytes.fromhex(p.read_text().splitlines()[0].split()[1])
assert len(x)==60

pad=bytes(range(60,256))
def mul(a,b):return b.translate(a+pad)
def closure(gens,d):
 dist={identity:0};q=[identity]
 for a in q:
  if dist[a]==d:continue
  for b in gens:
   c=mul(a,b)
   if c not in dist:dist[c]=dist[a]+1;q.append(c)
 return dist
boards=((0,1,2,5),(3,4,6,7))
small=[closure([moves[f+i] for i in (0,8) for f in b],4) for b in boards]
bank={}
for s in range(2):
 for a,da in small[s].items():
  for b,db in small[1-s].items():
   if not da or not db or da+db>5:continue
   c=mul(a,b)
   bank[c]=min(bank.get(c,99),da+db)
assert len(bank)==126064
G=group_actions()
turns={m:i for i,m in enumerate(moves)}
gx=set();gg=set();xs=0;goal_stab=[]
for p,c in G:
 inv=bytes(p.index(i) for i in range(60))
 rename=[turns[mul(inv,mul(m,p))] for m in moves]
 assert {rename[i]%8 for i in boards[0]} in [set(b) for b in boards]
 y=step(c,step(x,p))
 gx.add(y);xs+=y==x
 gy=step(c,step(frames[0],p))
 gg.add(gy)
 if gy==frames[0]:goal_stab.append((p,c))
assert len(gx)*xs==576 and len(gg)==12 and xs==1 and len(goal_stab)==48
def add(dst,state,cost):
 if cost<dst.get(state,99):dst[state]=cost
fwd={}
for g in frames:
 for a,cost in bank.items():add(fwd,step(g,a),cost)
rev={}
for a,cost in bank.items():add(rev,step(x,a),cost)
common=fwd.keys() & rev.keys()
# The twelve goal banks are disjoint in this example. Therefore full-group
# orbits of their union correspond to goal-stabilizer orbits in one bank.
one={step(frames[0],a):d for a,d in bank.items()}
assert len(one)*12==len(fwd)==12*len(bank)
seen=set()
orbit_hist=Counter()
orbit_sizes=Counter()
for y,d in one.items():
 if y in seen:continue
 orb={mul(c,mul(y,p)) for p,c in goal_stab}
 assert all(one.get(z)==d for z in orb)
 assert not (orb & seen)
 seen.update(orb)
 orbit_hist[d]+=1
 orbit_sizes[len(orb)]+=1
assert len(seen)==len(one)
print(json.dumps(dict(scope='B03, two-run endpoint cuts <=5 only; no remainder search.',
 group_order=len(G),goal_orbit=len(gg),goal_stabilizer=len(goal_stab),
 target_orbit=len(gx),target_stabilizer=xs,bank_actions=len(bank),
 goal_raw=len(frames)*len(bank),goal_distinct=len(fwd),
 target_raw=len(bank),target_distinct=len(rev),
 goal_min_cost_hist=dict(sorted(Counter(fwd.values()).items())),
 target_min_cost_hist=dict(sorted(Counter(rev.values()).items())),
 goal_bank_full_group_orbits=sum(orbit_hist.values()),
 goal_orbits_by_cost=dict(sorted(orbit_hist.items())),
 goal_bank_stabilizer_orbit_sizes=dict(sorted(orbit_sizes.items())),
 direct_intersection=len(common)),indent=2,sort_keys=True))
