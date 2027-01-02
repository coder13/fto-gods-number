"""Construct short legal full-state lifts of exceptional edge representatives."""
import argparse,json
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import moves,frames,play,undo,require
from family_wave_edge_runs_panel import mul,inv,edge,ID

def main():
 p=argparse.ArgumentParser()
 p.add_argument('representatives',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 t=perf_counter()
 sides=[]
 for faces in ((0,1,2,5),(3,4,6,7)):
  paths={ID:()};q=[ID]
  for x in q:
   for f in faces:
    for m in (f,f+8):
     y=mul(x,edge(moves[m]))
     if y not in paths:paths[y]=paths[x]+(m,);q.append(y)
  require(len(paths)==81,'side action');sides.append(paths)
 triples=[]
 for s in (0,1):
  out={}
  for x,u in sides[s].items():
   for y,v in sides[s^1].items():
    xy=mul(x,y)
    for z,w in sides[s].items():
     k=mul(xy,z);path=u+v+w
     old=out.get(k)
     if old is None or len(path)<len(old):out[k]=path
  triples.append(out)
 ordered=[sorted(d.items(),key=lambda x:(len(x[1]),x[1])) for d in triples]
 rows=[]
 for line in a.representatives.read_text().splitlines():
  raw,mass=line.split();target=bytes.fromhex(raw);found=None
  for fi,f in enumerate(frames):
   q=mul(inv(edge(f)),target)
   for side in (0,1):
    for left,w in ordered[side]:
     right=triples[side^1].get(mul(inv(left),q))
     if right is not None and len(w)+len(right)<=23:
      found=fi,w+right;break
    if found:break
   if found:break
  require(found is not None,'no 23-turn lift found')
  fi,w=found;x=play(frames[fi],w)
  require(edge(x)==target,'edge lift')
  require(check(x,undo(w),23)==frames[fi],'dual-model lift')
  rows.append(dict(edge=raw,edge_orbit_size=int(mass),frame=fi,
                   scramble=''.join(format(m,'x') for m in w),state=x.hex(),
                   turns=len(w)))
 a.output.write_text(json.dumps(rows,indent=2)+'\n')
 print(json.dumps(dict(lifts=len(rows),turns=[r['turns'] for r in rows],
                       seconds=perf_counter()-t),indent=2))
if __name__=='__main__':main()
