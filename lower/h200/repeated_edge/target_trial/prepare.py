"""Prepare fixed-prefix search tasks from a reconciled full-state TSV."""
import argparse,json,random,struct,sys,hashlib
from collections import deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from model import solved,frames,moves,allow,corner_tree,play
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('targets',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--count',type=int,default=64);p.add_argument('--prefixes',type=int,default=8)
 a=p.parse_args()
 if a.out.exists() or not 1<=a.count<=256 or not 1<=a.prefixes<=512:raise ValueError('bounds')
 rows=[];seen=set()
 for line in a.targets.read_text().splitlines():
  k,h=line.split();s=bytes.fromhex(h)
  if len(s)!=60 or s in seen:raise ValueError('target')
  seen.add(s);rows.append((k,s))
 if len(rows)<a.count:raise ValueError('insufficient targets')
 rows=sorted(rows,key=lambda x:sha(b'target-trial-v1:'+x[1]))[:a.count]
 corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
 cm=[[ci[bytes(c[m[i]] for i in range(24))] for m in moves] for c in corners]
 dist=[255]*11520;q=deque()
 for f in frames:
  i=ci[f[:24]]
  if dist[i]:dist[i]=0;q.append(i)
 while q:
  i=q.popleft()
  for j in cm[i]:
   if dist[j]==255:dist[j]=dist[i]+1;q.append(j)
 if 255 in dist:raise ValueError('corner coverage')
 data=bytearray(b''.join(moves)+allow+bytes(dist)+b''.join(frames))
 data.extend(struct.pack('<'+'H'*(11520*16),*(x for row in cm for x in row)))
 tasks=[];meta=[];rng=random.Random(230024)
 for key,s in rows:
  for rep in range(a.prefixes):
   for limit in (23,24):
    length=limit-7
    prefix=[]
    for _ in range(length):
     prefix.append(rng.choice([m for m in range(16) if not prefix or allow[16*prefix[-1]+m]]))
    z=play(s,prefix)
    tasks.append(z+struct.pack('<HBB',ci[z[:24]],prefix[-1],7))
    meta.append(dict(id=key,state=s.hex(),prefix=prefix,limit=limit))
 # Planted controls exercise early and full-tail positive cases.
 for n in range(16):
  prefix=[rng.randrange(16)];tail=[]
  for _ in range(n%5):
   m=rng.choice([m for m in range(16) if allow[16*prefix[-1]+m]])
   prefix.append(m)
  from model import undo
  s=play(solved,undo(prefix))
  z=play(s,prefix)
  tasks.append(z+struct.pack('<HBB',ci[z[:24]],prefix[-1],7))
  meta.append(dict(id=f'control:{n}',state=s.hex(),prefix=prefix,limit=23))
 a.out.mkdir(parents=True)
 (a.out/'tasks.bin').write_bytes(data+struct.pack('<I',len(tasks))+b''.join(tasks))
 (a.out/'tasks.json').write_text(json.dumps(meta,separators=(',',':'))+'\n')
 print(json.dumps(dict(tasks=len(tasks),targets=len(rows),sha256=sha(data+struct.pack('<I',len(tasks))+b''.join(tasks)))))
if __name__=='__main__':main()
