"""Independently replay sampled batched witnesses and audit the packed ledger."""
from pathlib import Path
import argparse,gzip,hashlib,json,sys,time,math
sys.dont_write_bytecode=True
p=argparse.ArgumentParser();p.add_argument("prefix");p.add_argument("--ledger",action="store_true")
args=p.parse_args()
root=Path(__file__).resolve().parent
prefix=Path(args.prefix)
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project))
from global_checker_route import A,End
from global_checker_guard_slice_seeds import S
from model import solved,step,play,undo,frames
from extend23 import check
t=time.monotonic()
manifest=json.loads((root/"manifest.json").read_text())
target=bytes(24)+bytes.fromhex((root/"body.hex").read_text())
corners=sorted(step(solved,p)[:24] for p in End(A).core)
ci={c:i for i,c in enumerate(corners)}
digits={36:0,37:1,38:2,41:3,39:0,40:1,42:2,43:3}
sites=sorted(j for j in range(36,60) if j not in S[0])
assert len(sites)==12
def rank_palette(x):
    d=[digits[x[j]] for j in sites]
    assert all(d.count(i)==3 for i in range(4))
    cnt=[3]*4;rank=0
    for v in reversed(d):
        for k in range(v):
            if not cnt[k]:continue
            cnt[k]-=1
            n=sum(cnt)
            rank+=math.factorial(n)//math.prod(math.factorial(c) for c in cnt)
            cnt[k]+=1
        assert cnt[v];cnt[v]-=1
    assert rank<369600
    return rank
def word(s):return [] if s=="-" else [int(c,16) for c in s]
samples=0;seen=set()
for line in Path(str(prefix)+".samples.tsv").read_text().splitlines():
    fr,w,l,r,y,ix,cost,side=line.split()
    fr,ix,cost,side=map(int,(fr,ix,cost,side))
    w,l,r=map(word,(w,l,r));y=bytes.fromhex(y)
    assert len(w+l+r)==cost<=23 and side in (0,1)
    faces=((0,1,2,5),(3,4,6,7))
    assert all(m%8 in faces[side] for m in l) and all(m%8 in faces[1-side] for m in r)
    assert play(frames[fr],w+l+r)==y
    assert check(y,undo(w+l+r),23)==frames[fr]
    assert y[24:36]==target[24:36]
    assert bytes(y[j] for j in S[0])==bytes.fromhex(manifest["fixed_palette"])
    assert ix==rank_palette(y)*11520+ci[y[:24]]
    samples+=1;seen.add(ix)
log=[json.loads(l) for l in Path(str(prefix)+".log").read_text().splitlines() if l.startswith("{")]
stop=next(r for r in log if r["event"]=="stop")
hist=stop["hist"];assert sum(hist)==manifest["population"]
receipt={}
if args.ledger:
    path=Path(str(prefix)+".ledger.gz")
    h=hashlib.sha256();counts=[0]*4;size=0
    lut=[[sum(((v>>(2*j))&3)==k for j in range(4)) for k in range(4)] for v in range(256)]
    with gzip.open(path,"rb") as f:
        for b in iter(lambda:f.read(8<<20),b""):
            h.update(b);size+=len(b)
            for v,n in __import__("collections").Counter(b).items():
                for k in range(4):counts[k]+=lut[v][k]*n
    assert size==(manifest["population"]+3)//4 and counts==hist
    receipt=dict(ledger_uncompressed_bytes=size,ledger_sha256=h.hexdigest(),
                 compressed_bytes=path.stat().st_size)
scope=("Fixed edge and named palette, all opposite palettes and corners; exhaustive canonical base openings through logged depth plus deterministic edge bridge and two runs." if any(r["event"] in ("depth","union") for r in log) or "bridge-alternatives" in prefix.parts else "Fixed edge and named palette, all opposite palettes and corners; sampled guided openings only.")
report=dict(scope=scope,
    population=manifest["population"],hist_0_unseen_1_le23_2_le22_3_le21=hist,
    le21=hist[3],le22=hist[2]+hist[3],le23=sum(hist[1:]),
    sample_dual_replayed=samples,distinct_sample_cells=len(seen),native=log,
    verification_seconds=time.monotonic()-t,**receipt)
Path(str(prefix)+".verification.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items() if k!="native"},indent=2))
