"""Export short entries and symmetry actions for the expanded A join."""
import argparse
from pathlib import Path
from family_wave_mixed_paired import Group,entries,TIPS,FLIP
from family_wave_mixed_incidence_verify import AS,BS
from global_checker_fixed13_ceiling import SIDE_B,conjugate
from global_checker_route import A
from model import group_actions,rotations,solved,require
def main():
 p=argparse.ArgumentParser()
 p.add_argument('receipts',type=Path);p.add_argument('out',type=Path)
 a=p.parse_args();a.out.mkdir(exist_ok=False)
 rows=entries(a.receipts);g=Group(A)
 sy=[p+c for p,c in group_actions() if {conjugate(p)[m]%8 for m in A}==set(range(8))-SIDE_B]
 require(len(sy)==288,'symmetry count')
 for name,seq in [('b',[r[0][0] for r in rows]),('bank',[x[0] for r in rows for x in r]),
                  ('ac',g.core),('at',g.trit),('rot',rotations),('sym',sy)]:
  (a.out/name).write_bytes(b''.join(seq))
 for name,seq in [('solved',solved),('bs',BS),('tips',sum(TIPS,())),('flip',FLIP)]:
  (a.out/name).write_bytes(bytes(seq))
if __name__=='__main__':main()
