"""Price the same fixed edge and all 24 named palettes using frozen loops.

No new edge targets are searched. The depth-ten projected census provides
the same arrival-cost lower bound separately for each named palette.
"""
from pathlib import Path
from collections import Counter
import json,math,os,struct,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import identity,group_actions
from global_checker_guard_slice_seeds import S
start=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pals=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
assert len(pals)==24
# Confirm distinct named-color orbits under actions preserving this side.
owners={}
for i,pal in enumerate(pals):
    col=dict(zip(S[0],pal))
    for p,c in group_actions():
        if not all(p[j] in col for j in S[0]):continue
        image=bytes(c[col[p[j]]] for j in S[0])
        assert image not in owners, (i,owners.get(image))
        owners[image]=i
assert len(owners)==24*288
body=bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
rem=list(range(12));rank=par=0
for i,v in enumerate(body[:12]):
    k=rem.index(v-24);rank+=k*math.factorial(11-i);par^=k&1;rem.pop(k)
assert not par
rank//=2
with (root/"body-mitm10.bin").open("rb") as f:
    for s in range(24):
        n=struct.unpack("<I",f.read(4))[0]
        assert all(r!=rank for r,d in struct.iter_unpack("<IB",f.read(5*n))),s
    assert not f.read(1)
physical=[]
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,h=line.split();p=bytes.fromhex(h);d=int(d)
    assert p[24:36]==identity[24:36]
    physical.append((p,d))
pos=list(range(24))+list(S[1]);loc={v:i for i,v in enumerate(pos)}
unit=bytes(range(36));population=11520*369600
def compose(p,q):return bytes(map(p.__getitem__,q))
rows=[]
for s,pal in enumerate(pals):
    named=dict(zip(S[0],pal));gens={}
    for p,d in physical:
        if not all(p[j] in named and named[p[j]]==named[j] for j in named):continue
        q=bytes(loc[p[j]] for j in pos)
        if d<gens.get(q,255):gens[q]=d
    assert gens[unit]==0
    non=[(p,d) for p,d in gens.items() if d]
    assert min(d for p,d in non)>=4 and max(d for p,d in non)<=6
    ball={unit:0}
    def add(p,d):
        if d<ball.get(p,255):ball[p]=d
    for p,d in non:add(p,d)
    for p,d in non:
        for q,e in non:
            if d+e<=12:add(compose(p,q),d+e)
    cheap=[(p,d) for p,d in non if d==4]
    for p,d in cheap:
        for q,e in cheap:
            pq=compose(p,q)
            for r,f in cheap:add(compose(pq,r),d+e+f)
    n=len(ball)
    rows.append(dict(slice=s,generators=len(gens),distinct_actions=n,
                     minimum_seed_count_lower_bound=(population+n-1)//n,
                     action_hist=dict(sorted(Counter(ball.values()).items()))))
out=dict(scope="Fixed edge and each named palette. Prefix needs at least 11 moves by the exhaustive depth-10 projection census. Remaining ≤12 moves use only frozen edge-identity words preserving that palette. Distinct actions bound endpoints per seed, with overlap ignored.",
         edge_rank=rank,bucket_population=population,projected_prefix_lower_bound=11,
         residual_budget_upper_bound=12,rows=rows,seconds=time.monotonic()-start)
(root/"kernel-ball-all.json").write_text(json.dumps(out,indent=2)+"\n")
print("slices",len(rows),"action range",min(r["distinct_actions"] for r in rows),
      max(r["distinct_actions"] for r in rows),"seed lower-bound range",
      min(r["minimum_seed_count_lower_bound"] for r in rows),
      max(r["minimum_seed_count_lower_bound"] for r in rows),"seconds",out["seconds"])
