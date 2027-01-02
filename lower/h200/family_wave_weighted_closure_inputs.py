"""Export old and new block inventories for exact position-overlap counting."""
import argparse,json
from pathlib import Path
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_incidence_verify import AS,mul
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate
from global_checker_route import A,B
from model import group_actions,rotations,solved,step,require

def main():
 p=argparse.ArgumentParser()
 for n in ('receipts','old','new','out'):p.add_argument(n,type=Path)
 p.add_argument('--compare-new',action='store_true')
 p.add_argument('--extra',type=Path)
 a=p.parse_args();a.out.mkdir(exist_ok=False)
 rows=entries(a.receipts);old=json.loads(a.old.read_text());new=json.loads(a.new.read_text())
 ga,gb=Group(A),Group(B)
 roots=[mul(rows[r['root']][0][0],rotations[r['rotation']]) for r in new['records']]
 prev=[mul(rows[r['root']][0][0],rotations[r['rotation']]) for r in old['certificates']]
 if a.extra:prev += [mul(rows[r['root']][0][0],rotations[r['rotation']]) for r in json.loads(a.extra.read_text())['records']]
 p,c=next((p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in A}==SIDE_B)
 swap=lambda x:step(c,step(x,p))
 bs=[swap(x) for x in roots] if a.compare_new else [r[0][0] for r in rows]+[swap(x) for x in prev]
 sy=[p+c for p,c in group_actions() if {conjugate(p)[m]%8 for m in B}==SIDE_B]
 for n,seq in [('a',roots),('b',bs),('ac',ga.core),('at',ga.trit),
               ('bc',gb.core),('bt',gb.trit),('rot',rotations),('sym',sy)]:
  (a.out/n).write_bytes(b''.join(seq))
 (a.out/'solved').write_bytes(solved);(a.out/'as').write_bytes(bytes(AS))
if __name__=='__main__':main()
