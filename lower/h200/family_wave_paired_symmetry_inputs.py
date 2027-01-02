"""Export checked inputs for exact symmetry-expanded position intersections."""
import argparse,json
from pathlib import Path
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import AS,mul
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate
from global_checker_route import A,B
from model import frames,group_actions,identity,require,rotations,solved,step

def main():
    p=argparse.ArgumentParser()
    for n in ('receipts','paired','out'):p.add_argument(n,type=Path)
    p.add_argument('--new-swapped',action='store_true')
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    rows=entries(a.receipts);data=json.loads(a.paired.read_text())
    ga,gb=Group(A),Group(B)
    aa=[mul(rows[c['root']][0][0],rotations[c['rotation']]) for c in data['certificates']]
    bb=[r[0][0] for r in rows]
    if a.new_swapped:
        p,c=next((p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in A}==SIDE_B)
        bb=[step(c,step(x,p)) for x in aa]
    syms=[(p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in B}==SIDE_B]
    require(len(syms)==288,'side-preserving symmetries')
    for name,seq in [('a',aa),('b',bb),('ac',ga.core),('at',ga.trit),
                     ('bc',gb.core),('bt',gb.trit),('rot',rotations),
                     ('sym',[p+c for p,c in syms])]:
        (a.out/name).write_bytes(b''.join(seq))
    (a.out/'solved').write_bytes(solved)
    (a.out/'as').write_bytes(bytes(AS))
if __name__=='__main__':main()
