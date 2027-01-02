"""Replay weighted closure intersections and price the new symmetry orbits."""
import argparse,json,hashlib
from collections import Counter
from pathlib import Path
from time import perf_counter
from extend23 import check,rename
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate
from global_checker_route import A,B,End
from model import frames,group_actions,play,require,rotations,step,undo

def main():
 p=argparse.ArgumentParser()
 for n in ('receipts','old','new','old_hits','new_hits','output'):p.add_argument(n,type=Path)
 p.add_argument('--extra',type=Path)
 a=p.parse_args();start=perf_counter()
 rows=entries(a.receipts);old=json.loads(a.old.read_text());new=json.loads(a.new.read_text())
 sy=group_actions()
 keep=[(p,c) for p,c in sy if {conjugate(p)[m]%8 for m in B}==SIDE_B]
 swap=next((p,c) for p,c in sy if {conjugate(p)[m]%8 for m in A}==SIDE_B)
 g=Group(A);choices=[mul(t,r) for t in g.trit for r in rotations]
 ea,eb=End(A),End(B)
 roots=[mul(rows[r['root']][0][0],rotations[r['rotation']]) for r in new['records']]
 orbits=[];allkeys=set()
 for x in roots:
  orbit={key(g,step(c,step(x,p)),choices) for p,c in keep}
  require(not orbit&allkeys,'duplicate new A orbit')
  allkeys.update(orbit);orbits.append(len(orbit))
 old_hits=[list(map(int,l.split())) for l in a.old_hits.read_text().splitlines()[1:]]
 new_hits=[list(map(int,l.split())) for l in a.new_hits.read_text().splitlines()[1:]]
 require(not new_hits,'new cross-side intersections need additional audit')
 old_count=Counter();seen=set()
 previous=[(r['root'],r['rotation']) for r in old['certificates']]
 if a.extra:previous += [(r['root'],r['rotation']) for r in json.loads(a.extra.read_text())['records']]
 for ai,ci,ti,bi,si,ri,cj,tj in old_hits:
  require((ai,ci,ti) not in seen,'duplicate position')
  seen.add((ai,ci,ti));old_count[ai]+=1
  rec=new['records'][ai];x=roots[ai]
  _,_,uw=rows[rec['root']][0]
  xw=rename(rotations[rec['rotation']],undo(uw))
  if bi<len(rows):
   z,_,w=rows[bi][0];zw=undo(w)
  else:
   ri0,qi0=previous[bi-len(rows)]
   z,_,w=rows[ri0][0];z=mul(z,rotations[qi0])
   zw=rename(rotations[qi0],undo(w))
   p0,c0=swap;z=step(c0,step(z,p0));zw=rename(p0,zw)
  p0,c0=keep[si];q=rotations[ri]
  z=mul(step(c0,step(z,p0)),q);zw=rename(q,rename(p0,zw))
  pa,pb=ea.path(81*ci+ti),eb.path(81*cj+tj)
  require(play(x,pa)==play(z,pb),'intersection paths')
  check(x,pa+undo(pb)+zw,limit=60)
 # Each new A orbit is disjoint from old A-typed blocks and from all other
 # new A orbits. Old B-typed closure includes swapped old A certificates.
 n=sum(orbits)*933120
 overlap=sum(orbits[i]*v for i,v in old_count.items())
 out=dict(new_A_classes=len(roots),new_A_blocks=sum(orbits),
          new_B_blocks=sum(orbits),orbit_size_histogram=dict(sorted(Counter(orbits).items())),
          old_intersections_per_representative=[old_count[i] for i in range(len(roots))],
          replayed_old_intersections=len(old_hits),new_cross_side_intersections=len(new_hits),
          new_A_positions=n,new_A_overlap_old=overlap,
          new_positions_after_full_symmetry_closure=2*(n-overlap),
          seconds=perf_counter()-start,
          scope='Increment relative to old packed B full symmetry closure plus the prior 8 A classes. '
                'Conditional on native weighted BFS and block partition. Other project inventories not subtracted; '
                'no Lean global credit.',
          input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (a.old,a.new,a.old_hits,a.new_hits)})
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 print({k:v for k,v in out.items() if k!='old_intersections_per_representative'})
if __name__=='__main__':main()
