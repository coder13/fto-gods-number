"""Replay sampled body-projection words and verify their stored edge heads."""
from pathlib import Path
import argparse,json,os,struct,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import frames,play
from global_checker_guard_slice_seeds import S
parser=argparse.ArgumentParser();parser.add_argument("--depth",type=int,default=7);args=parser.parse_args()
t=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pal=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
def rank(p):
    import math
    a=[c-24 for c in p];rem=list(range(12));v=par=0
    for i,c in enumerate(a):
        k=rem.index(c);v+=k*math.factorial(11-i);par^=k&1;rem.pop(k)
    assert not par
    return v//2
heads=[]
with (root/f"body-heads{args.depth}.bin").open("rb") as f:
    for _ in range(24):
        n=struct.unpack("<I",f.read(4))[0];a={}
        for _ in range(n):
            r,d=struct.unpack("<IB",f.read(5));assert r not in a;a[r]=d
        heads.append(a)
    assert not f.read(1)
n=0
for line in (root/f"body-samples{args.depth}.tsv").read_text().splitlines():
    p,fr,d,w,e=line.split();p,fr,d=map(int,(p,fr,d))
    u=[] if w=="-" else [int(c,16) for c in w]
    x=play(frames[fr],u)
    assert len(u)==d and bytes(x[j] for j in S[0])==pal[p]
    assert "".join(format(v-24,"x") for v in x[24:36])==e
    assert heads[p][rank(x[24:36])]<=d;n+=1
out=dict(samples_replayed=n,head_counts=[len(h) for h in heads],seconds=time.monotonic()-t)
(root/f"body-head-audit{args.depth}.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
