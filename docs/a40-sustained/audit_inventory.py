"""Audit the actual free-edge inventory and cross-round extension reuse.

Uses the same transformations as extension_count, with prior reservations
explicitly excluded. The inventory is scoped to the named source ledger.
"""
import argparse,gzip,hashlib,importlib.util,json,os,tempfile,time
from pathlib import Path
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--extra',type=Path)
p.add_argument('--output',type=Path,default=root/'inventory-audit.json')
a=p.parse_args()
old=json.load(gzip.open(root/'results.json.gz','rt'))['report']['rounds']
extra=json.load(gzip.open(a.extra,'rt')) if a.extra else []
rounds=old+extra
if not rounds:raise ValueError('no rounds')
plan=rounds[0]['selection'][:2]+[s for r in rounds for s in r['selection'][2:]]
uncovered=sum(int(l.split()[7])-int(l.split()[13]) for r in rounds for s in r['selection'][2:] for l in s['lanes'])
fresh=sum(sum(s['fresh']) for s in plan[2:])
binary=(root/'model').read_bytes()
offset=2*60+17*60+11520*24+576*120
N=416888
edges={bytes(x-24 for x in binary[offset+13*i:offset+13*i+12]):i for i in range(N)}
orders=bytearray(binary[offset+13*i+12] for i in range(N))
assert len(edges)==N and orders.count(1)==414834
prior=set(map(int,(root/'seen-edges.txt').read_text().split()))
start=time.monotonic()
with tempfile.TemporaryDirectory(prefix='fto-audit-') as tmp:
 d=Path(tmp); data=d/'jan1-gpu'/'data';data.mkdir(parents=True)
 for name in ('model.json','edge-actions.txt'):(data/name).symlink_to(root/'jan1-gpu'/'data'/name)
 (d/'jan1-cover').mkdir()
 (d/'jan1-cover'/'input2.txt').symlink_to(root/'jan1-cover'/'input2.txt')
 (data/'plan.json').write_text(json.dumps(plan))
 (data/'pipeline.json').write_text(json.dumps({'panels':{'held_out':{'uncovered':uncovered,'fresh_slices':fresh,'pipeline':{'warm_s':1}}}}))
 os.environ['FTO_PANEL_ROOT']=str(d)
 spec=importlib.util.spec_from_file_location('ext',root/'extension_count.py')
 ext=importlib.util.module_from_spec(spec);spec.loader.exec_module(ext)
 # Reserve all base slices and controls before calculating extension credit.
 base=[bytearray(N) for _ in rounds];base_all=set();seen=set(prior)
 for n,i,lane,t,edge in ext.lane_slices():
  key,order=ext.orbit(edge); idx=edges[key]
  assert orders[idx]==order
  base_all.add(idx)
  if i>=2:
   fresh_here=idx not in seen and order==1
   seen.add(idx)
   if fresh_here:base[(i-2)//12][idx]=1
 assert sum(sum(x) for x in base)==fresh,(sum(sum(x) for x in base),fresh)
 marks=[[bytearray(N) for _ in rounds] for _ in range(2)]
 A=(0,1,2,5,8,9,10,13)
 for n,i,lane,t,edge in ext.lane_slices():
  if i<2:continue
  r=(i-2)//12
  for a1 in A:
   step=ext.turn[a1](edge)
   for depth,b,position in [(0,-1,step)]:
    key,order=ext.orbit(position)
    if order==1:marks[depth][r][edges[key]]=1
   for b in range(16):
    if a1%8==b%8:continue
    key,order=ext.orbit(ext.turn[b](step))
    if order==1:marks[1][r][edges[key]]=1
 credited=set();reserved=set(prior)|base_all
 stats=[]
 for r in range(len(rounds)):
  bset={i for i,v in enumerate(base[r]) if v}
  bnew=bset-credited
  credited.update(bset)
  ds=[]
  for depth in range(2):
   candidates={i for i,v in enumerate(marks[depth][r]) if v}
   blocked=candidates&reserved
   eligible=candidates-reserved
   repeat=eligible&credited
   new=eligible-credited
   credited.update(new)
   ds.append(dict(candidate_free_edges=len(candidates),reserved_initial_or_base=len(blocked),
                  previously_credited=len(repeat),new=len(new)))
  stats.append(dict(round=r+1,base_new=len(bnew),depths=ds,cumulative_credit=len(credited)))
 free={i for i in range(N) if orders[i]==1}
 out=dict(rounds=len(rounds),free_edge_classes=len(free),initial_reserved_free=len(prior&free),
          base_fresh_credit=fresh,base_or_control_free=len(base_all&free),
          credited_free_edges=len(credited),free_outside_credit=len(free-credited),
          free_outside_initial_base_and_credit=len(free-(reserved|credited)),
          per_round=stats,elapsed_seconds=time.monotonic()-start,
          scope='Exact edge-class inventory for this source ledger. Extension candidates exclude all base/control and initially reserved edges. Counts do not certify full-state coverage.')
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k!='per_round'}),flush=True)
