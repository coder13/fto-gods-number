"""Replay position intersections and account for full symmetry closure."""
import argparse,json,hashlib
from pathlib import Path
from extend23 import check,rename
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate,invert
from global_checker_route import A,B,End
from model import frames,group_actions,identity,play,require,rotations,step,undo

def main():
 p=argparse.ArgumentParser()
 for n in ('receipts','paired','symmetry','hits','new_hits','output'):p.add_argument(n,type=Path)
 a=p.parse_args()
 rows=entries(a.receipts); d=json.loads(a.paired.read_text()); sym=json.loads(a.symmetry.read_text())
 sy=group_actions();ea,eb=End(A),End(B)
 keep=[(p,c) for p,c in sy if {conjugate(p)[m]%8 for m in B}==SIDE_B]
 require(len(keep)==288,'symmetry count')
 require(all(step(invert(p),step(r,p)) in rotations for p,c in sy for r in rotations),
         'rotation quotient')
 roots=[mul(rows[c['root']][0][0],rotations[c['rotation']]) for c in d['certificates']]
 hits=[list(map(int,l.split())) for l in a.hits.read_text().splitlines()[1:]]
 require(len(hits)==d['overlap']==24 and
         len({tuple(h[:3]) for h in hits})==len(hits),'hit count')
 counts=[0]*8
 for ai,ci,ti,bi,si,ri,cj,tj in hits:
  x=roots[ai];pa=ea.path(81*ci+ti);pb=eb.path(81*cj+tj)
  b,frame,w=rows[bi][0];p,c=keep[si];q=rotations[ri]
  z=mul(step(c,step(b,p)),q)
  require(play(x,pa)==play(z,pb),'intersection equality')
  zw=rename(q,undo(rename(p,w)))
  require(check(z,zw) in frames,'transformed B entry')
  check(x,pa+undo(pb)+zw,limit=60)
  counts[ai]+=1
 require(counts==[b['overlap'] for b in d['blocks']],'original overlap')
 nh=[l for l in a.new_hits.read_text().splitlines()[1:] if l.strip()]
 require(not nh,'new cross-side intersection requires replay')
 require(sym['A_blocks_equivalent_to_existing_B']==0 and
         sym['A_preserving_symmetry_classes']==8,'distinct blocks')
 sizes=[r['preserving_A_orbit_blocks'] for r in sym['records']]
 require(sizes==[24]*8,'orbit sizes')
 n=sum(sizes)*d['block_size']
 old_overlap=sum(c*s for c,s in zip(counts,sizes))
 # The A and B sides of the new symmetry orbit have equal size. Their
 # intersection is empty by the second run. The old orbit is invariant.
 marginal=2*(n-old_overlap)
 out=dict(original_A_representatives=8,A_orbit_blocks=sum(sizes),
          B_orbit_blocks=sum(sizes),positions_per_block=d['block_size'],
          old_B_full_symmetry_overlap_per_A_representative=counts,
          A_orbit_overlap_old=old_overlap,A_vs_new_B_orbit=0,
          new_positions_after_full_symmetry_closure=marginal,
          scope='Increment vs full symmetry closure of frozen packed B inventory only. '
                'Assumes the native A/B block partition and certificate criteria. '
                'No Lean A-certificate integration or global census credit is claimed.',
          inputs_sha256={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (a.receipts,a.paired,a.symmetry,a.hits,a.new_hits)})
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
