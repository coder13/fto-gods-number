"""Static physical checks for the corrected face and cut conventions."""
import json,sys
from pathlib import Path
from itertools import product
here=Path(__file__).resolve().parent; root=here.parents[1]
sys.path.insert(0,str(root/'lower/h200'))
from model import identity,moves,solved,frames,step,play,undo
A=(0,1,2,5); B=(3,4,6,7)
opposite=(7,6,3,4)
zone=tuple(range(24,36))+(45,46,47,48,49,50,54,55,56,57,58,59)
def cut(p):return bytes(zone.index(p[i]) for i in zone)
def comp(p,q):return bytes(p[i] for i in q)
raw=(here/'deep4-data/correct-geom.bin').read_bytes()
assert len(raw)==97*24
gm=[raw[24*i:24*i+24] for i in range(16)]
gt=[raw[24*i:24*i+24] for i in range(16,97)]
assert all(gm[m]==cut(moves[m]) for m in range(16))
assert all(gt[t]==cut(play(identity,[b for j,b in enumerate(B)
                      for _ in range(t//3**j%3)])) for t in range(81))
def add(a,b):
 return sum(((a//3**j+b//3**j)%3)*3**j for j in range(4))
def neg(a):return add(a,a)
ax=[next((3**j for j,b in enumerate(B)
          if comp(moves[m],moves[b])==comp(moves[b],moves[m])),1) for m in range(16)]
assert [ax[a] for a in A]==[27,9,1,3]
for a,b in zip(A,opposite):
 for u,v in product((a,a^8),(b,b^8)):
  assert comp(moves[u],moves[v])==comp(moves[v],moves[u])
# Check the local telescoping identity exhaustively. With this identity,
# induction over any interruption schedule cancels the carried shift.
local=0
for m in (*A,*(a^8 for a in A)):
 for a,last,w in product(range(81),range(81),range(3)):
  shift=ax[m]*w
  t=add(add(a,neg(last)),shift)
  left=comp(comp(gt[last],gt[t]),gm[m])
  right=comp(comp(gt[a],gm[m]),gt[shift])
  assert left==right
  local+=1
for a,last in product(range(81),repeat=2):
 assert comp(gt[last],gt[add(a,neg(last))])==gt[a]
# A synthetic six-interruption schedule exercises the corrected gate for
# every shift choice, comparing projected products with physical products.
schedule=[17,0,31,1,7,2,42,5,12,8,70,9,23]
def product_cut(seq,table):
 p=bytes(range(24))
 for m in seq:p=comp(p,table[m])
 return p
def tword(t):
 return [b for j,b in enumerate(B) for _ in range(t//3**j%3)]
goalword=[]
for i in range(0,12,2):goalword+=tword(schedule[i])+[schedule[i+1]]
goalword+=tword(schedule[12])
goal=product_cut(goalword,gm)
assert goal==cut(play(identity,goalword))
accepted=checked=0
for face in (*A,*(a+8 for a in A)):
 for shifts in product(range(3),repeat=6):
  last=0; word=[face]
  for i,w in enumerate(shifts):
   m=schedule[2*i+1]; shift=ax[m]*w
   t=add(add(schedule[2*i],neg(last)),shift)
   word+=tword(t)+[m];last=shift
  word+=tword(add(schedule[12],neg(last)))
  projected=product_cut(word,gm)
  assert projected==cut(play(identity,word))
  assert projected==comp(gm[face],goal)  # all commuting shifts telescope
  assert projected!=goal
  accepted+=projected==goal;checked+=1
# The same cancellation holds on actual coloured goal frames. The edge
# labels are distinct, so every signed face changes the initial cut.
for frame in frames:
 for face in range(16):
  assert bytes(play(frame,[face]+goalword)[i] for i in zone) != bytes(play(frame,goalword)[i] for i in zone)
# Recheck every depth-four full route including its charged normalizer.
data=json.loads((here/'deep4-mixed.json').read_text())['results']
for x in data:
 w=[int(c,16) for c in x['route']]
 z=bytes.fromhex(x['destination'])
 assert len(w)==x['cost']<=23
 assert play(frames[x['frame']],w)==z
 assert play(z,undo(w))==frames[x['frame']]
print(json.dumps(dict(move_cuts=16,trit_cuts=81,
 opposite_faces=list(zip(A,opposite)),signed_commutations=16,
 local_shift_identities=local,terminal_identities=81**2,
 synthetic_gate_cases=checked,synthetic_accepted=accepted,
 deep4_full_replays=len(data),scope='static conventions and fixed controls'),indent=2))
