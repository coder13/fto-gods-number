"""Independent Python checks of edge-kernel witnesses and short projected actions."""
from pathlib import Path
import json,math,os,struct,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import identity,moves,allow,play
from global_checker_guard_slice_seeds import S
t=time.monotonic()
def word(w):return [] if w=="-" else [int(c,16) for c in w]
n=0
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,p=line.split();u=word(w);p=bytes.fromhex(p)
    assert len(u)==int(d)<=6 and play(identity,u)==p and p[24:36]==identity[24:36]
    n+=1
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pal=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
native=[]
with (root/"edge-generators.bin").open("rb") as f:
    for p in pal:
        size=struct.unpack("<I",f.read(4))[0];row={}
        for _ in range(size):
            r,c=struct.unpack("<IB",f.read(5));assert r not in row;row[r]=c
        native.append(row)
    assert not f.read(1)
def rank_edge(x):
    a=list(x[24:36]);a=[v-24 for v in a];rank=par=0;remain=list(range(12))
    for i,v in enumerate(a):
        k=remain.index(v);rank+=k*math.factorial(11-i);par^=k&1;remain.pop(k)
    assert not par
    return rank//2
seen=[{} for _ in pal];words=0
def visit(x,d,last):
    global words
    words+=1
    fixed=bytes(x[j] for j in S[0])
    # A positional action moves the starting palette by indexing its source sites.
    ix=[S[0].index(j) for j in fixed]
    r=rank_edge(x)
    for i,p in enumerate(pal):
        if all(p[ix[j]]==p[j] for j in range(12)):
            seen[i][r]=min(seen[i].get(r,99),d)
    if d==4:return
    for m in range(16):
        if last==16 or allow[last*16+m]:visit(bytes(x[j] for j in moves[m]),d+1,m)
visit(identity,0,16)
for a,b in zip(seen,native):assert a=={r:d for r,d in b.items() if d<=4}
out=dict(kernel_witnesses_replayed=n,independent_words_through_depth4=words,
         all_24_palette_edge_actions_match_through_depth4=True,seconds=time.monotonic()-t)
(root/"projection-audit.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
