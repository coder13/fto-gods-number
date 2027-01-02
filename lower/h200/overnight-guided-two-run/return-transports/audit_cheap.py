"""Audit the ≤19/18/17 source ledger and independently replay its samples."""
from pathlib import Path
from collections import Counter
import argparse,gzip,hashlib,json,os,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import frames,play,undo
from extend23 import check
p=argparse.ArgumentParser();p.add_argument("prefix");a=p.parse_args()
t=time.monotonic();prefix=root/a.prefix
log=[json.loads(l) for l in Path(str(prefix)+".log").read_text().splitlines() if l.startswith("{")]
stop=next(r for r in log if r["event"]=="stop")
lut=[[sum((v>>(2*j)&3)==k for j in range(4)) for k in range(4)] for v in range(256)]
hist=[0]*4;size=0;h=hashlib.sha256()
with gzip.open(str(prefix)+".ledger.gz","rb") as f:
    for b in iter(lambda:f.read(8<<20),b""):
        h.update(b);size+=len(b)
        for v,n in Counter(b).items():
            for k in range(4):hist[k]+=lut[v][k]*n
assert size==1064448000 and hist==stop["hist"]
def word(s):return [] if s=="-" else [int(c,16) for c in s]
samples=0
for line in Path(str(prefix)+".samples.tsv").read_text().splitlines():
    fr,w,l,r,state,ix,cost,side=line.split()
    u=word(w)+word(l)+word(r);x=bytes.fromhex(state)
    assert len(u)==int(cost)<=19 and play(frames[int(fr)],u)==x
    check(x,undo(u),19);samples+=1
out=dict(scope="Source tiers 0 unseen, 1 ≤19, 2 ≤18, 3 ≤17.",hist=hist,
         sha256=h.hexdigest(),dual_replayed=samples,seconds=time.monotonic()-t)
Path(str(prefix)+".audit.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
