"""Bound fixed-bucket coverage from costed arrivals and frozen kernel loops.

A depth-ten projection census supplies a lower bound on every arrival at the
chosen edge and palette. This enumerates only actions of the already frozen
edge kernel, not new edge targets.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,math,os,struct,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import solved,identity,play
from global_checker_guard_slice_seeds import S
start=time.monotonic()
body=solved[:24]+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
named={j:body[j] for j in S[0]};pos=list(range(24))+list(S[1]);loc={v:i for i,v in enumerate(pos)}
def compose(p,q):return bytes(map(p.__getitem__,q))
gens={}
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,h=line.split();d=int(d);p=bytes.fromhex(h)
    if not all(p[j] in named and named[p[j]]==named[j] for j in named):continue
    q=bytes(loc[p[j]] for j in pos)
    assert p[24:36]==identity[24:36]
    if q not in gens or d<gens[q]:gens[q]=d
unit=bytes(range(36));assert gens[unit]==0
non=[(p,d) for p,d in gens.items() if d]
assert Counter(d for _,d in non)=={4:48,5:48,6:1104}
# The exhaustive 5+5 census excludes all direct arrivals within ten moves.
target=body[24:36]
rem=list(range(12));rank=par=0
for i,v in enumerate(target):
    k=rem.index(v-24);rank+=k*math.factorial(11-i);par^=k&1;rem.pop(k)
assert not par
rank//=2
with (root/"body-mitm10.bin").open("rb") as f:
    n=struct.unpack("<I",f.read(4))[0]
    assert all(r!=rank for r,d in struct.iter_unpack("<IB",f.read(5*n)))
# Any nonidentity loop costs at least four, so ≤12 admits at most three.
ball={unit:0}
def add(p,d):
    if d<ball.get(p,255):ball[p]=d
for p,d in non:add(p,d)
for p,d in non:
    for q,e in non:add(compose(p,q),d+e)
cheap=[p for p,d in non if d==4]
for p in cheap:
    for q in cheap:
        pq=compose(p,q)
        for r in cheap:add(compose(pq,r),12)
action_hist=Counter(ball.values())
# A positional action can collapse on repeated center colors.
initial=bytes(body[j] for j in S[1])
state_cost={}
for p,d in ball.items():
    corners=bytes(solved[p[j]] for j in range(24))
    centers=bytes(initial[p[j]-24] for j in range(24,36))
    k=corners+centers
    if d<state_cost.get(k,255):state_cost[k]=d
state_hist=Counter(state_cost.values())
t=12;maximum=len(ball);pop=11520*369600
out=dict(scope="Arbitrary prefix to this fixed edge and named palette, then frozen palette-preserving edge-kernel loops. The depth-10 projection census gives prefix cost at least 11. Action count bounds the number of endpoints per seed; no global proof or ETA.",
         edge_rank=rank,projected_prefix_lower_bound=11,residual_budget_upper_bound=t,
         generators=len(gens),distinct_actions=maximum,action_hist=dict(sorted(action_hist.items())),
         distinct_states_from_representative=len(state_cost),state_hist=dict(sorted(state_hist.items())),
         bucket_population=pop,minimum_seed_count_lower_bound=(pop+maximum-1)//maximum,
         seconds=time.monotonic()-start)
(root/"kernel-ball-bound.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
