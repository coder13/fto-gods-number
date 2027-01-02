import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import group_actions, solved
from global_checker_target_burnside import fixed_centres
G=list(group_actions());I=bytes(range(60));e=G.index((I,I))
def mul(g,h):
 p,c=g;q,d=h
 return q.translate(p+bytes(196)),c.translate(d+bytes(196))
idx={g:i for i,g in enumerate(G)}
seen=set()
with Path(__file__).with_name('prime.txt').open('w') as f:
 for i,g in enumerate(G):
  if i==e:continue
  p=(I,I);cycle=[]
  while True:
   p=mul(p,g);cycle.append(idx[p])
   if p==(I,I):break
  n=len(cycle)
  if any(n%d==0 for d in range(2,int(n**.5)+1)):continue
  key=frozenset(cycle)
  if key in seen:continue
  seen.add(key)
  print(fixed_centres(*g),g[0].hex(),g[1].hex(),file=f)
print('prime subgroups',len(seen))
