"""Dual-replay held-out transported witnesses from the depth-7 sample file."""
from pathlib import Path
from itertools import combinations
from random import Random
import json,struct,sys,time,os
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT", str(root.parents[1])))
outdir=root.parent/"transfer-depth7-audit"
outdir.mkdir(exist_ok=True)
sys.path.insert(0,str(project))
from model import solved,moves,frames,step,undo,group_actions
from global_checker_guard_slice_seeds import S,transform,inv
from global_checker_route import A,End
from extend23 import check,rename
t=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
images={}
for i,pal in enumerate(named):
    src=dict(zip(S[0],pal))
    for gi,(p,c) in enumerate(group_actions()):
        if all(p[j] in src for j in S[1]):
            q=bytes(c[src[p[j]]] for j in S[1]);assert q not in images
            images[q]=(i,inv(p),inv(c))
colors=(36,37,38,41);digit={c:i for i,c in enumerate(colors)}
def code(p):return sum(digit[c]<<(2*i) for i,c in enumerate(p))
codes=[]
for a in combinations(range(12),3):
    rest=tuple(i for i in range(12) if i not in a)
    for b in combinations(rest,3):
        rem=tuple(i for i in rest if i not in b)
        for c in combinations(rem,3):
            codes.append(sum(1<<(2*i) for i in b)+sum(2<<(2*i) for i in c)+
                         sum(3<<(2*i) for i in rem if i not in c))
rank={v:i for i,v in enumerate(sorted(codes))}
corners=sorted(step(solved,p)[:24] for p in End(A).core);ci={c:i for i,c in enumerate(corners)}
raw=(root/"edges.bin").read_bytes();edges={raw[i:i+12]:i//12 for i in range(0,len(raw),12)}
ne=len(edges)
candidates=[]
for line in (root.parent/"batch-edge/d7.samples.tsv").read_text().splitlines():
    fr,w,l,r,y,ix,cost,side=line.split();cost=int(cost)
    if cost>22:continue
    y=bytes.fromhex(y)
    word=lambda s:[] if s=="-" else [int(k,16) for k in s]
    w=word(w)+word(l)+word(r)
    for m in range(16):
        z=step(y,moves[m]);q=bytes(z[j] for j in S[1])
        if q not in images:continue
        i,hp,hc=images[q];out=transform(z,hp,hc)
        assert bytes(out[j] for j in S[0])==named[i]
        e=edges[out[24:36]];qi=rank[code(bytes(out[j] for j in S[1]))];co=ci[out[:24]]
        key=(((i*ne+e)*369600+qi)*11520+co)
        candidates.append((key,cost+1,out,rename(hp,undo(w+[m])),m,i))
assert candidates
chosen=candidates  # Audit every available held-out transported witness, without selecting by outcome.
rows=[]
for key,cost,state,sol,m,i in chosen:
    assert len(sol)==cost<=23 and check(state,sol,23) in frames
    rows.append(dict(key=key,tier=2 if cost<=22 else 1,cost=cost,state=state.hex(),
                     solution="".join(format(x,"x") for x in sol),move=m,slice=i))
with (outdir/"heldout.bin").open("wb") as f:
    for r in rows:f.write(struct.pack("<Q",(r["key"]<<2)|r["tier"]))
(outdir/"heldout.json").write_text(json.dumps(dict(candidates=len(candidates),replayed=len(rows),
    seconds=time.monotonic()-t,rows=rows),indent=2)+"\n")
print("dual replayed",len(rows),"of",len(candidates),"available in",time.monotonic()-t,flush=True)
