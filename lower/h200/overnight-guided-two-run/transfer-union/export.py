"""Build compact exact transfer routes for the 16-move, 24-slice pilot."""
from pathlib import Path
from itertools import combinations
import json,sys,struct,time,os
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project))
from model import solved,moves,step,group_actions
from global_checker_guard_slice_seeds import S,transform,inv
from global_checker_route import A,End
t=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named=[(r["side"],bytes.fromhex(o["representative"])) for r in plan["rows"] for o in r["color_orbits"]]
assert len(named)==24 and {s for s,p in named}=={0}
body=bytes(24)+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
assert bytes(body[j] for j in S[0])==named[0][1]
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
codes.sort();rank={v:i for i,v in enumerate(codes)}
group=group_actions()
# Every named palette has trivial stabilizer and all named orbits are disjoint.
images={};fixedimages=set();swaps=[]
for gi,(p,c) in enumerate(group):
    if p[S[1][0]] in S[0]:swaps.append((gi,inv(p),inv(c)))
for i,(_,pal) in enumerate(named):
    src=dict(zip(S[0],pal))
    stab=0
    for gi,(p,c) in enumerate(group):
        if all(p[j] in src for j in S[0]):
            q=bytes(c[src[p[j]]] for j in S[0]);fixedimages.add(q);stab+=q==pal
        if all(p[j] in src for j in S[1]):
            q=bytes(c[src[p[j]]] for j in S[1])
            assert q not in images;images[q]=(i,gi)
    assert stab==1
assert len(swaps)==288 and len(images)==6912
hindex={gi:k for k,(gi,_,_) in enumerate(swaps)}
corners=sorted(step(solved,p)[:24] for p in End(A).core)
assert len(corners)==len(set(corners))==11520
(root/"corners.bin").write_bytes(b"".join(corners))
with (root/"actions.bin").open("wb") as f:
    for m,move in enumerate(moves):
        for gi,hp,hc in swaps:
            f.write(bytes(move[hp[j]] for j in range(24))+hc[:24])
edges={body[24:36]:0};routes=[];bodies={}
for m,move in enumerate(moves):
    after=step(body,move)
    assert bytes(after[j] for j in S[0]) not in fixedimages
    im=inv(move)
    for q,(i,gi) in images.items():
        d=dict(zip(S[1],q))
        before=bytes(d[im[j]] for j in S[1]);qi=rank[code(before)]
        p,c=group[gi];hp,hc=inv(p),inv(c)
        x=bytearray(body)
        for j,v in zip(S[1],before):x[j]=v
        y=transform(step(bytes(x),move),hp,hc)
        assert bytes(y[j] for j in S[0])==named[i][1]
        ei=edges.setdefault(y[24:36],len(edges))
        q2=rank[code(bytes(y[j] for j in S[1]))]
        routes.append((qi,i,ei,q2,m*288+hindex[gi]))
        bodies[y[24:]]=(i,ei,q2)
routes.sort()
with (root/"routes.bin").open("wb") as f:
    for r in routes:f.write(struct.pack("<5I",*r))
edges_by_id=[None]*len(edges)
for e,i in edges.items():edges_by_id[i]=e
(root/"edges.bin").write_bytes(b"".join(edges_by_id))
# Check all paired images of the frozen six-run panel for matching bodies.
manifest=json.loads((root.parent/"six-run-panel-manifest.json").read_text())
named_ids={pal:i for i,(_,pal) in enumerate(named)}
panel_hits=[]
for row in manifest["bodies"]:
    x=bytes(24)+bytes.fromhex(row["body"])
    for gi,(p,c) in enumerate(group):
        y=transform(x,p,c)
        if bytes(y[j] for j in S[0]) in named_ids and y[24:] in bodies:
            panel_hits.append((row["slice"],row["sample"],gi))
assert not panel_hits, "Matching panel bodies need full corner comparison"
source_routes=sum(i==0 and e==0 for _,i,e,_,_ in routes)
report=dict(routes=len(routes),moves=16,targets=24,actions=16*288,edge_buckets=len(edges)-1,
    source_body_routes=source_routes,six_run_panel_matching_body_images=len(panel_hits),
    unique_target_bodies=len(bodies),seconds=time.monotonic()-t,
    scope="All named palette stabilizers are 1. After any single move the fixed side is outside all named orbits, so each output has exactly one named side and one representative.")
(root/"export.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2),flush=True)
