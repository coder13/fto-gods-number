"""Independently check projected distance tables on physical transitions."""
import argparse,json,random,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from model import frames,moves,play,solved

def rank(e):
 used=r=0
 for i,x in enumerate(e):
  r=r*(12-i)+x-(used&((1<<x)-1)).bit_count();used|=1<<x
 return r

def main():
 p=argparse.ArgumentParser();p.add_argument('tasks',type=Path);a=p.parse_args()
 b=a.tasks.read_bytes()
 off=16*60+256+11520+12*60+11520*16*2
 ds=[b[off+i*665280:off+(i+1)*665280] for i in range(2)]
 if any(len(d)!=665280 for d in ds):raise ValueError('table size')
 def h(s):
  pos=[0]*12
  for i,v in enumerate(s[24:36]):pos[v-24]=i
  return [ds[j][rank(pos[6*j:6*j+6])] for j in range(2)]
 if any(h(s)!=[0,0] for s in frames):raise ValueError('goal')
 rng=random.Random(1289);checks=0
 for _ in range(256):
  path=[rng.randrange(16) for _ in range(rng.randrange(24))]
  s=play(solved,path);hs=h(s)
  if max(hs)>len(path):raise ValueError('scramble bound')
  for m in range(16):
   ht=h(play(s,[m]))
   if any(abs(x-y)>1 for x,y in zip(hs,ht)):raise ValueError('transition')
   checks+=1
 print(json.dumps(dict(goal_frames=len(frames),physical_transitions=checks,passed=True)))
if __name__=='__main__':main()
