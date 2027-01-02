"""Reconstruct the physical state at the frozen wave186 hole coordinates.

No search is performed. Quotient BFS ordering follows proof/check.cpp.
"""
import json
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'lower/h200'))
from model import solved,identity,moves,step
from global_checker_route import factor

workspace=Path('data/experiments/month')
A=(0,1,2,5)
B=(3,4,6,7)
gen=(3,4,6,7,11,12,14,15)
ai=[36+3*f+i for f in A for i in range(3)]
bi=[45,46,47,48,49,50,54,55,56,57,58,59]
assert set(ai)|set(bi)==set(range(36,60)) and not set(ai)&set(bi)

def compose(x,p):return step(x,p)
def bfs(project):
    restricted=[bytes(moves[m][i] if i in project else i for i in identity) for m in gen]
    q=[identity];seen={identity}
    for p in q:
        for m in restricted:
            z=step(p,m)
            if z not in seen:seen.add(z);q.append(z)
    return q
support=set(range(24,36))|set(bi)
core=bfs(set(identity)-support)
trits=bfs(support)
assert len(core)==11520 and len(trits)==81
assert len({p[:24] for p in core})==11520
assert len({p[24:36] for p in trits})==81
# First-occurrence quotient orders agree with check.cpp's full-group BFS:
# each quotient is a homomorphism and uses the identical generator order.
row=next(l.split() for l in (Path(__file__).resolve().parent/'deep4-data/hole-draw55.tsv').read_text().splitlines()
         if l.split()[0]=='55')
y=bytes.fromhex(row[2]);assert len(y)==24
anchor=bytearray(solved)
anchor[24:36]=y[:12]
for i,c in zip(bi,y[12:]):anchor[i]=c
n=891279
digits=[(n//4**j)%4 for j in reversed(range(12))]
for i,d in zip(ai,digits):anchor[i]=36+A[d]
anchor=bytes(anchor)
assert anchor[:24]==solved[:24]
assert bytes(anchor[i] for i in list(range(24,36))+bi)==y
assert int(''.join(str(A.index(anchor[i]-36)) for i in ai),4)==n
p=step(core[3739],trits[42])
hole=step(anchor,p)
# The same coordinate must recover the same normalized anchor.
inverse=bytes(p.index(i) for i in identity)
assert step(hole,inverse)==anchor
print(json.dumps(dict(draw=55,key=n,corner_index=3739,trit_index=42,
    anchor=anchor.hex(),state=hole.hex(),group_action=p.hex(),
    scope='coordinate reconstruction only; no exclusion or solution proof'),indent=2))
