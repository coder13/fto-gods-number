"""Audit reversing inner and middle factors, retaining exact body checks."""
import argparse,json,re,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'lower/h200')]
from model import solved,identity,play,step
p=argparse.ArgumentParser()
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();start=time.monotonic()
s=(HERE/'MultiBody.lean').read_text()
def words(name):
 start=re.search(r'def '+name+r' : List \(List Move\) :=\s*',s).end()
 return json.JSONDecoder().raw_decode(s[start:])[0]
atoms=words('atomWords')
extra=words('extraWords')
mid=words('middleWords')
pairs=re.search(r'def correctionPairs : List \(Fin 17 × Fin 17\) :=\s*\[(.*?)\]',s,re.S).group(1)
pairs=[tuple(map(int,x)) for x in re.findall(r'\((\d+),(\d+)\)',pairs)]
base=[[]]+atoms
bank=[base[i]+base[j] for i,j in pairs]+extra
assert len(bank)==423
kp=[play(identity,w) for w in bank]
vp=[play(identity,w) for w in mid]
assert all(len(w)<=18 for w in bank) and all(len(w)<=4 for w in mid)
assert all(step(solved,k)[24:]==solved[24:] for k in kp)
assert all(step(solved,v)[24:36]==solved[24:36] for v in vp)
# Check the two earlier banks needed for the union comparison. Each of the
# 17 outer edges occurs only once in the depth-three bank, with the same word.
all_tails=words('allTailWords')
tail_by_edge={play(solved,w)[24:36]:w for w in all_tails}
tails=[[]]+[[i] for i in range(16)]
assert len(tail_by_edge)==len(all_tails)==1585
assert all(tail_by_edge[play(solved,w)[24:36]]==w for w in tails)
short=words('shortWords')
assert {play(identity,w) for w in short} <= set(kp)
assert len({x[24:] for x in (step(solved,v) for v in vp)})==len(vp)
before=after=added=0;valid_pairs=0
for v in vp:
 old={step(step(solved,k),v) for k in kp}
 base_state=step(solved,v)
 new=set()
 for k in kp:
  x=step(base_state,k)
  if x[24:]!=base_state[24:]:continue
  valid_pairs+=1;new.add(x)
 assert all(x[24:]==base_state[24:] for x in old|new)
 before+=len(old);after+=len(new);added+=len(new-old)
r=dict(middle_projections=len(mid),inner_words=len(bank),
       labelled_body_fixed=sum(k[24:]==identity[24:] for k in kp),
       valid_reversed_pairs=valid_pairs,old_states_per_outer=before,
       reversed_states_per_outer=after,additional_per_outer=added,
       additional_with_17_distinct_outer_edges=17*added,
       additional_over_wide_and_depth_three=17*added,
       seconds=round(time.monotonic()-start,3),
       scope='Fixed solved frame, same middle word and body-preserving reversed words only. Distinct middle bodies and outer edges use the existing Lean separation certificates. Other global inventories and symmetry are unreconciled.')
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
