"""Remove previously closed symmetry classes from the next weighted batch."""
import argparse,json
from pathlib import Path
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_B,conjugate
from global_checker_route import A,B
from model import group_actions,rotations,step,require
p=argparse.ArgumentParser()
for n in ('receipts','prior','current','output'):p.add_argument(n,type=Path)
a=p.parse_args();rows=entries(a.receipts);old=json.loads(a.prior.read_text());new=json.loads(a.current.read_text())
g=Group(A);choices=[mul(t,r) for t in g.trit for r in rotations]
sy=[(p,c) for p,c in group_actions() if {conjugate(p)[m]%8 for m in B}==SIDE_B]
def root(r):return mul(rows[r['root']][0][0],rotations[r['rotation']])
known=set()
for rec in old['records']:
 x=root(rec)
 for p,c in sy:known.add(key(g,step(c,step(x,p)),choices))
records=[];old_count=0
for rec in new['records']:
 if key(g,root(rec),choices) in known:old_count+=1
 else:records.append(rec)
print('matched prior',old_count,'of',len(old['records']))
out=dict(records=records,prior_classes=old_count,new_classes=len(records))
a.output.write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='records'})
