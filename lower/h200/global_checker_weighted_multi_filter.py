"""Check which multi-entry classes are absent from the prefix4 inventory."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from family_wave_mixed_paired import Group, entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_A, conjugate
from global_checker_route import A
from model import group_actions, rotations, step


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('receipts','multi','prefix4','output'):p.add_argument(name,type=Path)
    a=p.parse_args()
    rows=entries(a.receipts)
    multi=json.loads(a.multi.read_text())['records']
    old={bytes.fromhex(c['key']) for c in json.loads(a.prefix4.read_text())['records']}
    g=Group(A)
    choices=[mul(t,r) for t in g.trit for r in rotations]
    sy=[(p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in A}==SIDE_A]
    overlap=[]
    for i,c in enumerate(multi):
        x=rows[c['root']][0][0]
        if any(key(g,step(col,step(x,pos)),choices) in old for pos,col in sy):
            overlap.append(i)
    out=dict(multi_classes=len(multi),overlap_indices=overlap,
             absent_from_prefix4=len(multi)-len(overlap),
             inputs_sha256={p.name:sha256(p.read_bytes()).hexdigest()
                            for p in (a.multi,a.prefix4)},
             scope='Whole-block equivalence only. Position overlap is not measured.')
    with a.output.open('x') as f:json.dump(out,f,indent=2);f.write('\n')
    print(out)


if __name__=='__main__':main()
