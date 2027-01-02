"""Check all returned paths against physical and native models."""
import argparse,json,struct,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from model import play,frames
from extend23 import check
def main():
 p=argparse.ArgumentParser();p.add_argument('metadata',type=Path);p.add_argument('results',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 meta=json.loads(a.metadata.read_text());raw=a.results.read_bytes()
 if len(raw)!=14*len(meta):raise ValueError('result length')
 stats={};hits={};controls=0
 for task,row in zip(meta,struct.iter_unpack('<IBB8B',raw)):
  nodes,status,n,*path=row
  if status not in (0,1,2) or n>7:raise ValueError('result')
  k=str(task['limit'])+':'+str(status);stats[k]=stats.get(k,0)+1
  if status!=2:continue
  w=task['prefix']+path[:n];s=bytes.fromhex(task['state'])
  if len(w)>task['limit'] or play(s,w) not in frames:raise ValueError('path')
  check(s,w)
  if task['id'].startswith('control:'):controls+=1;continue
  old=hits.get(task['id'])
  if old is None or len(w)<len(old):hits[task['id']]=w
 if controls!=16:raise ValueError('controls')
 out=dict(statuses=stats,controls=controls,verified={k:''.join(format(m,'x') for m in w) for k,w in hits.items()},
          scope='Positive witnesses only. No distance-24 claim without complete exclusion through 23.')
 a.output.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
