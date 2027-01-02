"""Prepare an exact 13+14 entry / 10+9 continuation test."""
import argparse
from pathlib import Path
from family_wave_mixed_paired import entries
from family_wave_mixed_incidence_verify import inv,mul
from global_checker_route import A,B,End
from model import identity,play,require,group_actions,frames

def main():
 p=argparse.ArgumentParser();p.add_argument('receipts',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--prepend',action='store_true')
 p.add_argument('--all-faces',action='store_true')
 a=p.parse_args();a.out.mkdir(exist_ok=False)
 rows=entries(a.receipts);end=End(A)
 require(max(end.depth)==11 and end.depth.count(11)==32 and end.depth.count(10)==2457,
         'A distance census')
 core={p[:24]:i for i,p in enumerate(end.core)}
 trit={p[24:36]:i for i,p in enumerate(end.trit)}
 misses10=[mul(end.core[i//81],end.trit[i%81]) for i,d in enumerate(end.depth) if d>10]
 misses9=[mul(end.core[i//81],end.trit[i%81]) for i,d in enumerate(end.depth) if d>9]
 bad=bytearray(933120)
 for x in misses10:
  for y in misses9:
   z=mul(x,inv(y));ci=core[z[:24]];ti=trit[z[24:36]]
   require(mul(end.core[ci],end.trit[ti])==z,'full product')
   bad[81*ci+ti]=1
 require(sum(bad)==53604,'weighted forbidden offsets')
 for name,seq in [('roots',[r[0][0] for r in rows]),
                  ('bank',[play(frames[fr],[m,*w]) if a.prepend else play(x,[m]) for r in rows for x,fr,w in r for f in (range(8) if a.all_faces else B) for m in (f,f+8)]),
                  ('core',end.core),('trit',end.trit)]:
  (a.out/name).write_bytes(b''.join(seq))
 from family_wave_mixed_incidence_verify import BS
 from model import solved,rotations
 from global_checker_fixed13_ceiling import SIDE_B,conjugate
 sy=[p+c for p,c in group_actions() if {conjugate(p)[m]%8 for m in B}==SIDE_B]
 require(len(sy)==288,'symmetries')
 (a.out/'sym').write_bytes(b''.join(sy))
 (a.out/'bs').write_bytes(bytes(BS));(a.out/'solved').write_bytes(solved)
 (a.out/'rot').write_bytes(b''.join(rotations));(a.out/'bad').write_bytes(bad)
if __name__=='__main__':main()
