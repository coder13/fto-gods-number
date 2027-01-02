"""Small exact control for the edge join. Compile the deep native with 2+2."""
import argparse,struct,subprocess,sys,tempfile,json
from itertools import product
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'lower/h200')]
from model import solved,moves,play
p=argparse.ArgumentParser()
p.add_argument('--native',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
def key(s):return sum((b-24)<<(4*i) for i,b in enumerate(s[24:36]))
dist={}
for n in range(5):
 for w in product(range(16),repeat=n):
  dist.setdefault(key(play(solved,w)),n)
queries=list(dist)
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 (d/'model').write_bytes(b''.join(moves)+solved)
 (d/'queries').write_bytes(b''.join(struct.pack('<Q',k) for k in queries))
 r=subprocess.run([str(a.native),str(d/'model'),str(d/'queries'),str(d/'matches')],
                  capture_output=True,text=True,check=True)
 matches=dict(struct.iter_unpack('<QQ',(d/'matches').read_bytes()))
 assert len(matches)==len(queries)
 for i,packed in matches.items():
  w=[]
  while packed:w.append((packed&31)-1);packed>>=5
  assert len(w)==dist[queries[i]] and key(play(solved,w))==queries[i]
report=dict(passed=True,front=2,back=2,queries=len(queries),native=r.stderr.strip(),
            scope='All distinct edge projections through depth four, independently enumerated.')
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
