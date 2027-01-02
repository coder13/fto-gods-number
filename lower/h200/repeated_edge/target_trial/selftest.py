"""Compare native bounded search with independent shallow physical enumeration."""
import argparse,json,random,struct,subprocess,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from model import allow,corner_tree,frames,moves,play,solved,undo

def main():
 p=argparse.ArgumentParser();p.add_argument('tables',type=Path);p.add_argument('executable',type=Path);a=p.parse_args()
 corners={c:i for i,c in enumerate(sorted(corner_tree()))}
 # Tables are exactly the fixed-size prefix of the prepared task file.
 size=16*60+256+11520+12*60+11520*16*2+2*665280
 tables=a.tables.read_bytes()[:size]
 if len(tables)!=size:raise ValueError('tables')
 rng=random.Random(51023);cases=[]
 for i in range(64):
  budget=1+i%3
  w=[rng.randrange(16) for _ in range(i%5)]
  s=play(solved,undo(w))
  cases.append((s,budget))
 def search(s,left,last=16):
  if s in frames:return ()
  if not left:return None
  for m in range(16):
   if last!=16 and not allow[16*last+m]:continue
   ans=search(play(s,[m]),left-1,m)
   if ans is not None:return (m,)+ans
  return None
 expected=[search(s,k) for s,k in cases]
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp)
  (d/'in').write_bytes(tables+struct.pack('<I',len(cases))+b''.join(
    s+struct.pack('<HBB',corners[s[:24]],16,k) for s,k in cases))
  subprocess.run([str(a.executable.resolve()),str(d/'in'),str(d/'out'),'20000'],check=True)
  rows=list(struct.iter_unpack('<IBB8B',(d/'out').read_bytes()))
 for ans,(_,status,n,*path) in zip(expected,rows):
  if status==1 or (status==2)!=(ans is not None) or (ans is not None and tuple(path[:n])!=ans):
   raise ValueError('physical oracle mismatch')
 print(json.dumps(dict(cases=len(cases),found=sum(x is not None for x in expected),physical_oracle_match=True)))
if __name__=='__main__':main()
