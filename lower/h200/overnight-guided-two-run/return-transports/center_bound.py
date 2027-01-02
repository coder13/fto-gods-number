"""Combine exact center projection distances with the restricted edge closure."""
from pathlib import Path
from collections import deque
from itertools import combinations
import json,os,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import moves,frames
from global_checker_guard_slice_seeds import S
t=time.monotonic();sites=S[0];colors=(39,40,42,43);digit={c:i for i,c in enumerate(colors)}
def code(x):return sum(digit[x[j]]<<(2*k) for k,j in enumerate(sites))
codes=[]
for a in combinations(range(12),3):
    rest=tuple(i for i in range(12) if i not in a)
    for b in combinations(rest,3):
        rem=tuple(i for i in rest if i not in b)
        for c in combinations(rem,3):
            codes.append(sum(1<<(2*i) for i in b)+sum(2<<(2*i) for i in c)+
                         sum(3<<(2*i) for i in rem if i not in c))
rank={v:i for i,v in enumerate(sorted(codes))}
assert len(rank)==369600
luts=[]
for m in moves:
    tab=[[0]*256 for _ in range(3)]
    for out,j in enumerate(sites):
        src=sites.index(m[j])
        for v in range(256):tab[src//4][v]|=((v>>(2*(src%4)))&3)<<(2*out)
    luts.append(tab)
def act(v,t):return t[0][v&255]|t[1][(v>>8)&255]|t[2][v>>16]
goals={code(f) for f in frames};assert len(goals)==12
dist=bytearray([255])*len(rank);q=deque(goals)
for g in goals:dist[rank[g]]=0
while q:
    v=q.popleft();d=dist[rank[v]]+1
    for tab in luts:
        u=act(v,tab);i=rank[u]
        if dist[i]==255:dist[i]=d;q.append(u)
assert 255 not in dist
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pal=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
heights=[dist[rank[sum(digit[c]<<(2*k) for k,c in enumerate(p))]] for p in pal]
(root/"edge-budgets.bin").write_bytes(bytes(23-h for h in heights))
(root/"center-distances.json").write_text(json.dumps(dict(center_lower_bounds=heights),indent=2)+"\n")
if "--distances-only" in sys.argv:
    print("center lower bounds",heights,flush=True);raise SystemExit(0)
closure=[json.loads(l) for l in (root/"edge-closure-bounded.jsonl").read_text().splitlines()]
assert len(pal)==len(closure)==24 and [r["slice"] for r in closure]==list(range(24))
rows=[]
for i,p in enumerate(pal):
    v=sum(digit[c]<<(2*k) for k,c in enumerate(p));h=dist[rank[v]]
    budget=23-h;hist=closure[i]["cost_hist"];k=sum(hist[:budget+1])
    rows.append(dict(slice=i,center_lower_bound=h,remaining_budget=budget,
        reachable_edge_actions=k,minimum_seed_edges=(239500800+k-1)//k))
out=dict(scope="Restricted routes starting at a seed in the same named slice, then concatenating ≤6-turn palette-preserving words. Ignores free centers/corners and assumes every seed has minimum possible center cost. No bound on unrestricted solutions or routes that change the palette between segments.",
         edge_population=239500800,rows=rows,seconds=time.monotonic()-t)
(root/"center-edge-bound.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
