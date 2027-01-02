"""Replay and deduplicate weighted 13/14 prefix-search certificates."""
import argparse,json,hashlib
from pathlib import Path
from time import perf_counter
from extend23 import check,rename
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_batch_generate import entry
from global_checker_fixed13_ceiling import SIDE_B,conjugate
from global_checker_route import A,B,End
from model import frames,group_actions,play,require,rotations,step,undo

def main():
 p=argparse.ArgumentParser()
 for n in ('receipts','paired','prefix_tokens','hits','output'):p.add_argument(n,type=Path)
 a=p.parse_args();start=perf_counter()
 rows=entries(a.receipts);prior=json.loads(a.paired.read_text())
 tokens=list(map(int,a.prefix_tokens.read_text().split()))
 ga,gb=Group(A),Group(B);end=End(A)
 ca=[mul(t,r) for t in ga.trit for r in rotations]
 cb=[mul(t,r) for t in gb.trit for r in rotations]
 sy=[(p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in B}==SIDE_B]
 existing=set()
 for cert in prior['certificates']:
  x=mul(rows[cert['root']][0][0],rotations[cert['rotation']])
  for p,c in sy:existing.add(key(ga,step(c,step(x,p)),ca))
 bkeys={key(gb,r[0][0],cb) for r in rows}
 core={p[:24]:i for i,p in enumerate(ga.core)}
 trit={p[24:36]:i for i,p in enumerate(ga.trit)}
 def rank(p):
  ci,ti=core[p[:24]],trit[p[24:36]]
  require(mul(ga.core[ci],ga.trit[ti])==p,'rank')
  return 81*ci+ti
 misses=[mul(ga.core[i//81],ga.trit[i%81]) for i,d in enumerate(end.depth) if d>10]
 found={};safe=0;equiv_b=0
 for line in a.hits.read_text().splitlines()[1:]:
  ri,qi,pi,m,n,o,p4,p5,ci,ti=map(int,line.split())
  r,w=entry(tokens[pi],0);w=tuple(w[:9])+(m,n,o,p4,p5)
  require(len(w)==14,'entry depth')
  y=play(frames[r],w)
  x,_,u=rows[ri][0];q=rotations[qi];x=mul(x,q)
  d=mul(ga.core[ci],ga.trit[ti]);di=inv(d)
  require(play(x,end.path(81*ci+ti))==y,'alignment')
  require(all(end.depth[rank(mul(di,z))]<=9 for z in misses),'weighted coverage')
  check(x,rename(q,undo(u)));check(y,undo(w),limit=14)
  k=key(ga,x,ca);safe+=1
  # Check full B symmetry equivalence for this A block.
  if k not in found:
   orbit={key(ga,step(c,step(x,p)),ca) for p,c in sy}
   swapped=any(key(gb,step(c,step(x,p)),cb) in bkeys
               for p,c in group_actions()
               if {conjugate(p)[m]%8 for m in A}==SIDE_B)
   found[k]=dict(root=ri,rotation=qi,token=str(tokens[pi]),
                 scramble=''.join('0123456789abcdef'[v] for v in w),
                 core=ci,trit=ti,previous_A=bool(orbit&existing),
                 equivalent_old_B=swapped,orbit_keys=orbit)
   equiv_b+=swapped
 # Canonicalize overlapping symmetry images of different new representatives.
 neworbits={min(v['orbit_keys']):v for v in found.values()
            if not v['previous_A'] and not v['equivalent_old_B']}
 records=[]
 for k,v in found.items():
  v.pop('orbit_keys');records.append(dict(key=k.hex(),**v))
 out=dict(replayed_safe_joins=safe,distinct_A_blocks=len(found),
          previous_A_symmetry_classes=sum(v['previous_A'] for v in found.values()),
          equivalent_old_B_blocks=equiv_b,new_A_symmetry_classes=len(neworbits),
          records=records,seconds=perf_counter()-start,
          scope='Native weighted criterion conditional on exact A BFS. Full 60/72 entry replays. '
                'No global credit or complete position-overlap accounting for new classes.',
          hits_sha256=hashlib.sha256(a.hits.read_bytes()).hexdigest())
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 print({k:v for k,v in out.items() if k!='records'})
if __name__=='__main__':main()
