"""Independent inventory of all forced entrances under the selected one-side guard."""
import csv,sys,itertools
from collections import Counter
from pathlib import Path
from fractions import Fraction
data=iter([bytes(map(int,l.split())) for l in Path('model.txt').read_text().splitlines()])
moves=[next(data) for _ in range(16)]
goals=[next(data) for _ in range(12)]
A,B,S=next(data),next(data),next(data)
G=[(v[:60],v[60:]) for v in itertools.islice(data,576)]
chosen=list(data)
assert len(chosen)==24
def act(x,p):return bytes(x[j] for j in p)
def project(p):return bytes(S.index(p[j]) for j in S)
def orbit(x):
 return {bytes(c[x[j]] for j in project(p)) for p,c in G if p[S[0]] in S}
select={x:i for i,a in enumerate(chosen) for x in orbit(a)}
assert len(select)==6912
colors=sorted(set(act(goals[0],S)))
assert len(colors)==4
def allrows(prefix=b'',left=(3,3,3,3)):
 if not any(left):
  yield prefix
  return
 for i,n in enumerate(left):
  if n:
   yield from allrows(prefix+bytes([colors[i]]),left[:i]+(n-1,)+left[i+1:])
line0=bytes(range(60))
line1=set(moves)
line2={act(a,b) for a in moves for b in moves}-{line0}-line1
assert len(line2)==208
t1=list(map(project,line1))
t2=list(map(project,line2))  # retain multiplicity for different full actions
visited=set(); forced=Counter(); depths=Counter(); nhit=Counter()
for x in allrows():
 if x in visited: continue
 orb=orbit(x)
 assert not orb&visited
 visited.update(orb)
 n=len(orb)
 if x in select:
  depths[0]+=n
  continue
 if any(act(x,p) in select for p in t1):
  depths[1]+=n
  continue
 hits=[select[y] for p in t2 if (y:=act(x,p)) in select]
 assert hits
 depths[2]+=n;nhit[len(hits)]+=n
 if len(hits)==1:forced[hits[0]]+=n
assert len(visited)==369600 and depths=={0:6912,1:93312,2:269376}
print('Distance to a selected target:',sorted(depths.items()))
print('Exactly two turns, by number of distinct eligible full actions:',sorted(nhit.items()))
print('Unique full actions, by target orbit:', sorted(forced.items()))
cap={int(row['selected_index']):Fraction(int(row['upper_tuples']),int(row['population'])) for row in csv.DictReader(open('selected.csv')) if row['runs']=='8'}
total=sum(n*(1-cap[i]) for i,n in forced.items())/369600
print('Uncovered fraction at least:',total,float(total))
print('Uncovered fixed-frame positions at least:', total*376897600550338560000000)
