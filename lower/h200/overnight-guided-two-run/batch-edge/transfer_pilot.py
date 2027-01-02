"""Price one real turn of reuse from the packed bucket into named slice 0.

The chosen move and destination are fixed in advance. No new edge search.
The result counts project classes, using the trivial palette stabilizer and
checking that the other side cannot also represent the named palette.
"""
from pathlib import Path
from itertools import combinations
from operator import itemgetter
import gzip,json,sys,time,os
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project))
from model import solved,moves,frames,step,undo,group_actions
from global_checker_guard_slice_seeds import S,transform,inv
from global_checker_route import A,End
from extend23 import check,rename
t=__import__("time").monotonic()
prefix=sys.argv[1] if len(sys.argv)>1 else "d7"
assert prefix in ("d7","d8-union")
move_id=0
move=moves[move_id];imove=inv(move)
body=bytes(24)+bytes.fromhex((root/"body.hex").read_text())
p0=bytes(body[j] for j in S[0]);free_sites=S[1]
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
codes.sort();pr={v:i for i,v in enumerate(codes)}
def palette(rank):
    v=codes[rank];return bytes(colors[(v>>(2*i))&3] for i in range(12))
group=group_actions()
fixed_stab=[(p,c) for p,c in group if all(p[j] in S[0] for j in S[0]) and
    bytes(c[body[p[j]]] for j in S[0])==p0]
assert len(fixed_stab)==1
after=step(body,move)
p_after=bytes(after[j] for j in S[0])
# The fixed side after this move is outside the named palette's full orbit.
assert not any(all(p[j] in S[0] for j in S[0]) and
    bytes(c[body[p[j]]] for j in S[0])==p_after for p,c in group)
corners=sorted(step(solved,p)[:24] for p in End(A).core)
ci={c:i for i,c in enumerate(corners)};assert len(ci)==11520
# Each group element taking P0 to a free-side palette supplies the unique
# inverse mapping of that palette to the named representative.
src=dict(zip(S[0],p0));routes=[];needed=set()
edge_ids={body[24:36]:0};target_bodies={}
for p,c in group:
    if not all(p[j] in src for j in free_sites):continue
    q_after=bytes(c[src[p[j]]] for j in free_sites)
    d=dict(zip(free_sites,q_after))
    q_before=bytes(d[imove[j]] for j in free_sites)
    qi=pr[code(q_before)]
    hp,hc=inv(p),inv(c)
    x=bytearray(body)
    for j,v in zip(free_sites,q_before):x[j]=v
    y=transform(step(bytes(x),move),hp,hc)
    assert bytes(y[j] for j in S[0])==p0
    q2=pr[code(bytes(y[j] for j in free_sites))]
    e=y[24:36]
    if e not in edge_ids:edge_ids[e]=len(edge_ids)
    ei=edge_ids[e]
    target_bodies[y[24:]]=(ei,q2)
    if ei==0:needed.add(q2)
    needed.add(qi)
    get=itemgetter(*(move[hp[j]] for j in range(24)))
    tr=hc+bytes(196)
    cm=[ci[bytes(get(v)).translate(tr)] for v in corners]
    assert len(set(cm))==11520
    routes.append((qi,ei,q2,cm,hp,hc))
assert len(routes)==len({r[0] for r in routes})==288
# Read only required palette rows from the packed ledger.
rows={}
with gzip.open(root/(prefix+".ledger.gz"),"rb") as f:
    index=0
    while block:=f.read(2880*128):
        assert len(block)%2880==0
        n=len(block)//2880
        for j in range(n):
            if index+j in needed:rows[index+j]=block[j*2880:(j+1)*2880]
        index+=n
assert index==369600 and len(rows)==len(needed)
def val(q,c):return (rows[q][c>>2]>>(2*(c&3)))&3
# Output status 2 means ≤22, 1 means ≤23. The source status 3 means ≤21.
generated={}
raw22=raw23=0
for qi,ei,q2,cm,hp,hc in routes:
    row=rows[qi]
    for corner,outcorner in enumerate(cm):
        v=(row[corner>>2]>>(2*(corner&3)))&3
        if v<2:continue
        raw23+=1;raw22+=v==3
        outv=2 if v==3 else 1
        key=(ei*369600+q2)*11520+outcorner
        if outv>generated.get(key,0):generated[key]=outv
overlap22=overlap23=0
for key,v in generated.items():
    z,co=divmod(key,11520);ei,qi=divmod(z,369600)
    if ei==0:
        old=val(qi,co)
        overlap23+=old>=1
        overlap22+=v>=2 and old>=2
unique22=sum(v>=2 for v in generated.values());unique23=len(generated)
# Replay available stored witness samples after the real turn and paired action.
by_q={qi:(hp,hc) for qi,_,_,_,hp,hc in routes}
replayed=0
for pth in sorted(root.glob(prefix+".samples.tsv")):
    for line in pth.read_text().splitlines():
        fr,w,l,r,y,ix,cost,side=line.split()
        if int(cost)>22:continue
        y=bytes.fromhex(y);qi=int(ix)//11520
        if qi not in by_q:continue
        hp,hc=by_q[qi]
        dec=lambda s:[] if s=="-" else [int(k,16) for k in s]
        w=dec(w)+dec(l)+dec(r)
        out=transform(step(y,move),hp,hc)
        sol=rename(hp,undo(w+[move_id]))
        assert len(sol)==int(cost)+1 and check(out,sol,23) in frames
        replayed+=1
        if replayed>=32:break
    if replayed>=32:break
# Compare the generated states with all 48 six-run panel bodies, including
# all paired images. This is a scoped archive check, not global novelty.
manifest=json.loads((root.parent/"six-run-panel-manifest.json").read_text())
matches={}
source_body_matches=0
for rec in manifest["bodies"]:
    b=bytes.fromhex(rec["body"])
    for p,c in group:
        y=transform(bytes(24)+b,p,c)
        srcmatch=y[24:36]==body[24:36] and bytes(y[j] for j in S[0])==p0
        dst=target_bodies.get(y[24:])
        if srcmatch or dst is not None:
            source_body_matches+=srcmatch
            matches.setdefault(f"{rec['slice']}/{rec['sample']}",[]).append((b,p,c,srcmatch,dst))
panel_generated=set();panel_source=set();panel_replayed=0
if matches:
    for line in gzip.open(Path(os.environ["FTO_SIX_RUN_WITNESSES"]),"rt"):
        name,ix,w=line.split()
        if name not in matches:continue
        ix=int(ix);w=[int(z,16) for z in w]
        for b,p,c,srcmatch,dst in matches[name]:
            y=transform(corners[ix]+b,p,c);sol=rename(p,w)
            assert check(y,sol,23) in frames
            panel_replayed+=1
            if srcmatch:
                panel_source.add((pr[code(bytes(y[j] for j in free_sites))],ci[y[:24]]))
            if dst is not None:
                ei,qi=dst;key=(ei*369600+qi)*11520+ci[y[:24]]
                if key in generated:panel_generated.add(key)
panel_generated_overlap=len(panel_generated)
panel_source_overlap=sum(val(q,c)>=1 for q,c in panel_source if q in rows)
# If matching source-body images exist, their palette rows must be available
# for an exact overlap check. None exist for the frozen 48-body panel.
assert not panel_source or all(q in rows for q,c in panel_source)
native=[json.loads(l) for l in (root/(prefix+".log")).read_text().splitlines() if l.startswith("{")]
hist=next(r["hist"] for r in native if r["event"]=="stop")
base22=hist[2]+hist[3];base23=sum(hist[1:])
report=dict(scope="One move (0) appended, then paired symmetry to named slice 0; from the fixed-edge/palette ledger only.",
    source=prefix,source_palette_stabilizer=1,unique_source_palettes=len(routes),
    destination_edge_buckets=len(edge_ids)-1,raw22=raw22,raw23=raw23,
    distinct22=unique22,distinct23=unique23,overlap_source22=overlap22,overlap_source23=overlap23,
    new22=unique22-overlap22,new23=unique23-overlap23,
    union_with_source22=base22+unique22-overlap22,
    union_with_source23=base23+unique23-overlap23,
    dual_replayed_transfers=replayed,six_run_panel_matching_body_images=sum(map(len,matches.values())),
    six_run_panel_generated_overlap23=panel_generated_overlap,six_run_panel_replayed=panel_replayed,seconds=__import__("time").monotonic()-t,
    limitations="No novelty against other ledgers or full slice coverage. Each output has only one side in the named palette orbit; its stabilizer is trivial, so representative equality is exact project equivalence.")
(root/(prefix+"-one-move-pilot.json")).write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
