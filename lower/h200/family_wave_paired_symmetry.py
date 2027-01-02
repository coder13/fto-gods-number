"""Check whether paired A blocks add blocks after side-exchanging symmetries.

Keys identify whole checkerboard blocks modulo free rotations. This measures
block equivalence, not the union cardinality of all symmetry-lifted positions.
"""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

from family_wave_mixed_paired import Group, entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_A, SIDE_B, conjugate
from global_checker_route import A, B
from model import frames, group_actions, moves, require, rotations, step

def run(receipts, paired):
    start=perf_counter()
    rows=entries(receipts)
    data=json.loads(paired.read_text())
    ga,gb=Group(A),Group(B)
    choices=lambda g:[mul(t,r) for t in g.trit for r in rotations]
    ca,cb=choices(ga),choices(gb)
    bkeys={key(gb,pair[0][0],cb) for pair in rows}
    aa=[mul(rows[c['root']][0][0],rotations[c['rotation']])
        for c in data['certificates']]
    require(len(bkeys)==data['distinct_B_blocks'] and len(aa)==data['distinct_A_blocks'],
            'inventory')
    require(len({key(ga,x,ca) for x in aa})==len(aa),'distinct A')
    syms=[]
    for p,c in group_actions():
        z=conjugate(p)
        side={z[m]%8 for m in A}
        require(side in (SIDE_A,SIDE_B),'side map')
        require(step(c,step(frames[0],p)) in frames,'goal map')
        syms.append((p,c,side==SIDE_B))
    require(sum(s for _,_,s in syms)==288,'swap count')
    records=[]
    aclasses=set()
    for i,x in enumerate(aa):
        hit=[]
        same=set()
        for j,(p,c,swap) in enumerate(syms):
            y=step(c,step(x,p))
            if swap:
                k=key(gb,y,cb)
                if k in bkeys:hit.append(j)
            else:
                same.add(key(ga,y,ca))
        require(key(ga,x,ca) in same,'identity')
        aclasses.add(min(same))
        records.append(dict(a_index=i,swap_maps_to_existing_B=bool(hit),
                            matching_symmetry_indices=hit,
                            preserving_A_orbit_blocks=len(same)))
    return dict(receipts_sha256=hashlib.sha256(receipts.read_bytes()).hexdigest(),
                paired_sha256=hashlib.sha256(paired.read_bytes()).hexdigest(),
                original_B_blocks=len(bkeys),original_A_blocks=len(aa),
                A_preserving_symmetry_classes=len(aclasses),
                A_blocks_equivalent_to_existing_B=sum(r['swap_maps_to_existing_B'] for r in records),
                records=records,seconds=perf_counter()-start,
                scope='Whole-block equivalence only. Partial intersections of distinct symmetry-lifted blocks are not counted.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('receipts','paired','output'):p.add_argument(n,type=Path)
    a=p.parse_args();r=run(a.receipts,a.paired)
    a.output.write_text(json.dumps(r,indent=2)+'\n')
    print({k:v for k,v in r.items() if k!='records'})
