"""Bounded positive-only projection peeling with one shortest edge entrance."""
import argparse,json,re,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'lower/h200'),str(HERE.parents[1]/'upper')]
from model import solved,moves,identity,play,step,undo,frames,group_actions
p=argparse.ArgumentParser()
p.add_argument('--depth',type=int,choices=(6,10),default=6)
p.add_argument('--native',type=Path,required=True)
p.add_argument('--coordinator',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();start=time.monotonic()
def words(t,n,after):
 return json.loads(re.search(r'def '+n+r' : List \(List Move\) :=\s*(\[.*?\])\s*def '+after,t,re.S).group(1))
s=(HERE/'MultiBody.lean').read_text();c=a.coordinator.read_text()
mid=words(s,'middleWords','middleWord');inner=words(s,'shortWords','shortWord')
v,w,z=[words(c,n+'Words',n) for n in 'vwz']
# Keep distinct full states at each body projection, with the cheapest word.
middle={}
for label,ws in [('nested',mid),('chain',[x+y for x in w for y in v])]:
 for word in ws:
  state=play(solved,word);key=state[24:]
  middle.setdefault(key,[]).append((label,word))
inside={'nested':{play(solved,x):x for x in inner},
        'chain':{play(solved,x):x for x in z}}
actions=group_actions()
targets=[(k,bytes.fromhex(x)) for k,x in
         (l.split() for l in (HERE/'symbolic-targets/long/residual.tsv').read_text().splitlines())]
def edgekey(s):return sum((b-24)<<(4*i) for i,b in enumerate(s[24:36]))
def decode(w):
 r=[]
 while w:r.append((w&31)-1);w>>=5
 return r
with tempfile.TemporaryDirectory() as td:
 d=Path(td);(d/'model').write_bytes(b''.join(moves)+solved)
 with (d/'queries').open('wb') as f:
  for _,x in targets:
   for p,c in actions:
    y=bytes(x[j] for j in p).translate(c+bytes(range(60,256)))
    f.write(struct.pack('<Q',edgekey(y)))
 q=subprocess.run([str(a.native),str(d/'model'),str(d/'queries'),str(d/'matches')],
                  check=True,capture_output=True,text=True)
 matches=list(struct.iter_unpack('<QQ',(d/'matches').read_bytes()))
hits={};bodyhits=0
for index,packed in matches:
 ti,gi=divmod(index,len(actions));key,x=targets[ti];p,c=actions[gi]
 y=bytes(x[j] for j in p).translate(c+bytes(range(60,256)))
 u=decode(packed)
 for label,v in middle.get(play(y,undo(u))[24:],[]):
  bodyhits+=1
  base=play(y,undo(u)+undo(v));k=inside[label].get(base)
  if k is None:continue
  word=undo(u)+undo(v)+undo(k)
  if len(word)>23:continue
  assert play(y,word)==solved
  inv=bytes(p.index(i) for i in identity)
  rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
  backmap=tuple(rename.index(i) for i in range(16))
  word=[backmap[m] for m in word]
  assert play(x,word) in frames
  if key not in hits or len(word)<len(hits[key]['word']):
   hits[key]=dict(word=''.join(format(m,'x') for m in word),action=gi,bank=label)
from extend23 import check
for key,x in targets:
 if key in hits:check(x,[int(m,16) for m in hits[key]['word']])
r=dict(targets=len(targets),actions=len(actions),edge_matches=len(matches),
       body_matches=bodyhits,hits=hits,native=q.stderr.strip(),
       seconds=round(time.monotonic()-start,3),
       edge_depth=a.depth,scope='One selected shortest edge word per projection within the requested bound, using the supplied native executable; middle and corner banks charged exactly. A miss is not an exclusion.')
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
