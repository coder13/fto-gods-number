"""Audit full-key intersections, including new A/B cross intersections."""
import argparse,json,hashlib
from collections import Counter
from pathlib import Path
from time import perf_counter
from extend23 import check,rename
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_paired_overlap import key
from family_wave_mixed_incidence_verify import mul
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate
from global_checker_route import A,B,End
from model import group_actions,play,require,rotations,step,undo

p=argparse.ArgumentParser()
for n in ('receipts','paired','new','old_hits','cross_hits','output'):p.add_argument(n,type=Path)
p.add_argument('--extra',type=Path)
a=p.parse_args();start=perf_counter()
rows=entries(a.receipts);old=json.loads(a.paired.read_text());new=json.loads(a.new.read_text())['records']
prev=[(r['root'],r['rotation']) for r in old['certificates']]
if a.extra:prev += [(r['root'],r['rotation']) for r in json.loads(a.extra.read_text())['records']]
roots=[mul(rows[r['root']][0][0],rotations[r['rotation']]) for r in new]
g=Group(A);choices=[mul(t,r) for t in g.trit for r in rotations]
sy=group_actions()
keep=[(p,c) for p,c in sy if {conjugate(p)[m]%8 for m in B}==SIDE_B]
swap=next((p,c) for p,c in sy if {conjugate(p)[m]%8 for m in A}==SIDE_B)
ea,eb=End(A),End(B)
allkeys=set();sizes=[]
for x in roots:
 orbit={key(g,step(c,step(x,p)),choices) for p,c in keep}
 require(not orbit&allkeys,'duplicate new orbit')
 allkeys.update(orbit);sizes.append(len(orbit))
def readhits(path):
 return [tuple(map(int,l.split())) for l in path.read_text().splitlines()[1:]]
oh,ch=readhits(a.old_hits),readhits(a.cross_hits)
oldpos={(i,c,t) for i,c,t,*_ in oh};crosspos={(i,c,t) for i,c,t,*_ in ch}
require(len(oldpos)==len(oh) and len(crosspos)==len(ch),'unique positions')
def root_solution(ri,qi):
 _,_,w=rows[ri][0]
 return mul(rows[ri][0][0],rotations[qi]),rename(rotations[qi],undo(w))
def verify(hits,cross):
 for ai,ci,ti,bi,si,ri,cj,tj in hits:
  x,xw=root_solution(new[ai]['root'],new[ai]['rotation'])
  if cross:
   z,zw=root_solution(new[bi]['root'],new[bi]['rotation'])
   p,c=swap;z=step(c,step(z,p));zw=rename(p,zw)
  elif bi<len(rows):
   z,_,w=rows[bi][0];zw=undo(w)
  else:
   ri0,qi0=prev[bi-len(rows)];z,zw=root_solution(ri0,qi0)
   p,c=swap;z=step(c,step(z,p));zw=rename(p,zw)
  p,c=keep[si];q=rotations[ri]
  z=mul(step(c,step(z,p)),q);zw=rename(q,rename(p,zw))
  pa,pb=ea.path(81*ci+ti),eb.path(81*cj+tj)
  require(play(x,pa)==play(z,pb),'full alignment')
  check(x,pa+undo(pb)+zw,limit=60)
verify(oh,False);verify(ch,True)
weighted=lambda s:sum(sizes[i] for i,_,_ in s)
n=sum(sizes)*933120;o=weighted(oldpos);cross=weighted(crosspos);both=weighted(oldpos&crosspos)
out=dict(classes=len(roots),orbit_sizes=sizes,new_A_blocks=sum(sizes),new_B_blocks=sum(sizes),
         new_A_positions=n,new_A_overlap_old=o,new_A_overlap_new_B=cross,
         triple_overlap_old_new_A_new_B=both,
         net_new_positions=2*(n-o)-(cross-both),
         representative_old_hits=len(oh),representative_cross_hits=len(ch),
         scope='Full-key exact intersections with packed B + paired A + explicit extra inventories. '
               'Other full-family inventories excluded. Conditional on native block certificates.',
         seconds=perf_counter()-start,
         inputs_sha256={q.name:hashlib.sha256(q.read_bytes()).hexdigest()
                         for q in (a.paired,a.new,a.old_hits,a.cross_hits,*([a.extra] if a.extra else []))})
a.output.write_text(json.dumps(out,indent=2)+'\n')
print({k:v for k,v in out.items() if k!='orbit_sizes'})
