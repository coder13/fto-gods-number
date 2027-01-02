"""Verify expanded joins and compare against the previously closed A orbit."""
import argparse,json,hashlib
from pathlib import Path
from time import perf_counter
from extend23 import check,rename
from family_wave_mixed_paired import Group,entries,nonexceptional
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_B,conjugate
from global_checker_route import A,B,End
from model import frames,group_actions,play,require,rotations,step,undo

def main():
 p=argparse.ArgumentParser()
 for n in ('receipts','paired','hits','output'):p.add_argument(n,type=Path)
 a=p.parse_args();start=perf_counter()
 rows=entries(a.receipts);d=json.loads(a.paired.read_text())
 sy=[(p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in B}==SIDE_B]
 g=Group(A);end=End(A);choices=[mul(t,r) for t in g.trit for r in rotations]
 prior=set()
 for cert in d['certificates']:
  x=mul(rows[cert['root']][0][0],rotations[cert['rotation']])
  for p,c in sy:prior.add(key(g,step(c,step(x,p)),choices))
 require(len(prior)==192,'prior A orbit')
 found=set();lines=a.hits.read_text().splitlines()[1:]
 for line in lines:
  ri,si,qi,bi,ci,ti=map(int,line.split())
  p,c=sy[si];q=rotations[qi]
  root,_,w=rows[ri][0];x=mul(step(c,step(root,p)),q)
  y,_,v=rows[bi//2][bi%2]
  action=mul(g.core[ci],g.trit[ti]);path=end.path(81*ci+ti)
  require(nonexceptional(action) and play(x,path)==y,'join')
  check(x,rename(q,undo(rename(p,w))))
  check(x,path+undo(v),limit=24)
  k=key(g,x,choices);require(k in prior,'new A block outside previous closure')
  found.add(k)
 out=dict(join_certificates=len(lines),distinct_A_blocks=len(found),
          previously_closed_A_blocks=len(prior),new_A_blocks=len(found-prior),
          seconds=perf_counter()-start,hits_sha256=hashlib.sha256(a.hits.read_bytes()).hexdigest(),
          scope='B-preserving symmetry images and free rotations of packed roots, against original short entries. All joins replayed in both models.')
 a.output.write_text(json.dumps(out,indent=2)+'\n');print(out)
if __name__=='__main__':main()
