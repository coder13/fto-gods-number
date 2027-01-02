"""Export costed pairs of frozen loops that fix all corner sites."""
from pathlib import Path
import json,os,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import identity,play,undo
from global_checker_guard_slice_seeds import S
t=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pal=bytes.fromhex(plan["rows"][0]["color_orbits"][0]["representative"])
named=dict(zip(S[0],pal));free=list(S[1])
body=bytes(24)+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
assert bytes(body[j] for j in S[0])==pal
initial=bytes(body[j] for j in free)
colors=sorted(set(initial));assert len(colors)==4 and all(initial.count(c)==3 for c in colors)
def compose(p,q):return bytes(map(p.__getitem__,q))
def inverse(p):
    r=bytearray(len(p))
    for i,v in enumerate(p):r[v]=i
    return bytes(r)
groups={}
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,h=line.split();d=int(d);p=bytes.fromhex(h)
    if not all(p[j] in named and named[p[j]]==named[j] for j in named):continue
    groups.setdefault(p[:24],[]).append((d,[] if w=="-" else [int(c,16) for c in w],p))
best={bytes(range(12)):(0,[])}
loc={v:i for i,v in enumerate(free)}
for row in groups.values():
    for d,w,p in row:
        for e,v,q in row:
            z=compose(p,inverse(q))
            assert z[:36]==identity[:36] and all(z[j] in named and named[z[j]]==named[j] for j in named)
            perm=bytes(loc[z[j]] for j in free)
            if perm not in best or d+e<best[perm][0]:best[perm]=(d+e,w+undo(v))
def enc(x):return sum(colors.index(c)<<(2*i) for i,c in enumerate(x))
with (root/"pure-centers.tsv").open("w") as f:
    f.write(f"{enc(initial)}\n")
    for perm,(d,w) in sorted(best.items(),key=lambda z:(z[1][0],z[0])):
        p=play(identity,w)
        assert len(w)==d and p[:36]==identity[:36]
        assert bytes(loc[p[j]] for j in free)==perm
        assert all(p[j] in named and named[p[j]]==named[j] for j in named)
        f.write(f'{d}\t{"".join(format(m,"x") for m in w) or "-"}\t{perm.hex()}\n')
print("exported",len(best),"costed pure-center actions",time.monotonic()-t)
