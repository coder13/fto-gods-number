"""Independently decode a single frozen wave186 head and check block alignment."""
import json,sys
from pathlib import Path
from functools import cache
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'lower/h200'))
from model import solved,identity,moves,step,play,frames,group_actions,undo
from global_checker_route import factor
W=Path('data/experiments/month')
A=(0,1,2,5); B=(3,4,6,7); BF=B+tuple(b+8 for b in B)
ai=[36+3*f+i for f in A for i in range(3)]
bi=[45,46,47,48,49,50,54,55,56,57,58,59]
support=set(range(24,36))|set(bi)
K,_=factor(BF,set(identity)-support)
T,_=factor(BF,support)
assert len(K)==11520 and len(T)==81
ki={p[:24]:i for i,p in enumerate(K)}
tr=[bytes(p[i] if i in support else i for i in identity) for n in range(81)
    for p in [play(identity,[b for j,b in enumerate(B) for _ in range((n//3**j)%3)])]]
ti={p[24:36]:i for i,p in enumerate(tr)}
data=(W/'pair.in').read_bytes()
cost=[data[12+36*11520+11532*i+12:12+36*11520+11532*(i+1)] for i in range(81)]
def split(p):
 k=ki[p[:24]];t=ti[p[24:36]]
 assert step(K[k],tr[t])==p
 return k,t
def price(p):
 k,t=split(p);return cost[t][k]
@cache
def expand(n):
 t,k=divmod(n,11520)
 p=step(K[k],tr[t]);d=cost[t][k]
 if d==0:assert p==identity;return ''
 for m in BF:
  q=step(p,moves[m^8])
  if price(q)==d-1:return expand_index(q)+format(m,'x')
 raise AssertionError('no predecessor')
def expand_index(p):
 k,t=split(p);return expand(t*11520+k)
labels=sorted({c for p,c in group_actions() if p==identity})
def inv(p):return bytes(p.index(i) for i in range(len(p)))
lines=(Path(__file__).resolve().parent/'deep4-data/hole-head-controls.tsv').read_text().splitlines()
line=next(l for l in lines if (int(l.split()[5])>=24)==('--mixed' in sys.argv))
row=list(map(int,line.split()))
i,key,k,t,d,j,*z=row
assert (i,key)==(55,891279)
face=j//24-1;j%=24
w=(format(face,'x') if face>=0 else '')+''.join(format(r,'x') if a%2 else expand(r) for a,r in enumerate(z))
start=step(inv(labels[j]),solved)
x=play(start,[int(c,16) for c in w])
assert start in frames and len(w)==d+6 and len(w)<=23
assert play(x,undo([int(c,16) for c in w]))==start
# The canonical block is compared after undoing a physical B action.
y=bytes.fromhex(next(l.split()[2] for l in (Path(__file__).resolve().parent/'deep4-data/hole-draw55.tsv').read_text().splitlines() if l.split()[0]==str(i)))
cut=lambda s:bytes(s[p] for p in list(range(24,36))+bi)
# Compare against all right B-trit edge/palette alignments in full coordinates.
expected={bytes(y[([*range(24,36),*bi].index(tri[p]))] for p in [*range(24,36),*bi]) for tri in tr}
aligned = cut(x) in expected
vis={step(solved,p)[:24]:j for j,p in enumerate(K)}
corner_match = vis.get(x[:24])==k
print(json.dumps(dict(draw=i,key=key,head=w,cost=len(w),frame=frames.index(start),
    endpoint=x.hex(),cut=cut(x).hex(),aligned=aligned,corner_match=corner_match,expected_cut=y.hex(),
    native_replay=True),indent=2))
