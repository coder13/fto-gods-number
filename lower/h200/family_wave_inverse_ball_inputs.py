"""Export frozen inventories and concrete scrambles for an inverse-ball pilot."""
import argparse,json,random
from pathlib import Path
from family_wave_mixed_paired import entries,Group
from family_wave_mixed_incidence_verify import mul,inv,AS
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate
from global_checker_route import A,B,End
from model import group_actions,identity,play,require,rotations,solved,step
p=argparse.ArgumentParser()
for n in ('receipts','prefix4','multi','out'):p.add_argument(n,type=Path)
p.add_argument('--samples',type=int,default=4)
a=p.parse_args();a.out.mkdir(exist_ok=False)
rows=entries(a.receipts);ga,gb=Group(A),Group(B);end=End(A)
require(0<a.samples<=16,'bounded samples')
sy=group_actions()
keep=[p+c for p,c in sy if {conjugate(p)[m]%8 for m in B}==SIDE_B]
swap=next((p,c) for p,c in sy if {conjugate(p)[m]%8 for m in A}==SIDE_B)
old=[mul(rows[r['root']][0][0],rotations[r['rotation']])
     for f in (a.prefix4,a.multi) for r in json.loads(f.read_text())['records']]
# Prior eight paired A blocks are supplied alongside the prefix4 records.
from pathlib import Path
paired=json.loads(Path('results/family-wave/paired-symmetry/paired-overlap-final.json').read_text())
old += [mul(rows[r['root']][0][0],rotations[r['rotation']]) for r in paired['certificates']]
p0,c0=swap
b=[r[0][0] for r in rows]+[step(c0,step(x,p0)) for x in old]
ids=sorted(random.Random(63124).sample(range(len(rows)),a.samples))
words=[rows[i][0][2] for i in ids]
require(all(len(w)==13 for w in words),'entry length')
require(len(keep)==288 and len(sy)==576,'symmetries')
seqs=[('b',b),('bc',gb.core),('bt',gb.trit),
      ('gi',[inv(mul(end.core[i//81],end.trit[i%81])) for i,d in enumerate(end.depth) if d<=10]),
      ('wi',[inv(play(identity,w)) for w in words]),('sym',keep),
      ('all',[p+c for p,c in sy]),('swap',[p0+c0]),('rot',rotations)]
for name,seq in seqs:(a.out/name).write_bytes(b''.join(seq))
(a.out/'solved').write_bytes(solved);(a.out/'as').write_bytes(bytes(AS))
(a.out/'provenance.json').write_text(json.dumps(dict(rows=ids,words=[''.join(format(m,'x') for m in w) for w in words],
  old_B_roots=len(b),ball_size=sum(d<=10 for d in end.depth)),indent=2)+'\n')
