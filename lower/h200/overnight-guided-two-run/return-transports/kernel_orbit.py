"""Compute the unpriced orbit of existing edge-and-palette-preserving loops.

This is a capacity ceiling for a restricted family. Arbitrary repetitions are
allowed, so it does not certify any 23-turn bound.
"""
from pathlib import Path
from collections import deque, Counter
import json, math, os, sys, time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import identity,moves,play
from global_checker_guard_slice_seeds import S
start=time.monotonic()
def compose(p,q):
    return tuple(map(p.__getitem__,q))
def inverse(p):
    r=[0]*len(p)
    for i,v in enumerate(p):r[v]=i
    return tuple(r)

class Chain:
    """Deterministic Schreier stabilizer chain, with all base points."""
    def __init__(self,n):
        self.n=n;self.unit=tuple(range(n));self.gens=[];self.rebuild()
    def rebuild(self):
        self.levels=[]
        for i in range(self.n):
            gs=[g for d,g in self.gens if d>=i]
            tr={i:self.unit};queue=deque([i])
            while queue:
                x=queue.popleft()
                for g in gs:
                    y=g[x]
                    if y not in tr:tr[y]=compose(g,tr[x]);queue.append(y)
            self.levels.append((gs,tr,{x:inverse(t) for x,t in tr.items()}))
    def residue(self,p,begin=0):
        for i in range(begin,self.n):
            x=p[i];inv=self.levels[i][2]
            if x==i:continue
            if x not in inv:return i,p
            p=compose(inv[x],p)
        assert p==self.unit
        return self.n,p
    def add(self,p,begin=0):
        i,r=self.residue(p,begin)
        if i==self.n:return False
        self.gens.append((i,r));self.rebuild();return True
    def close(self):
        passes=0
        while True:
            passes+=1;changed=False
            for i,(gs,tr,inv) in enumerate(self.levels):
                for x,t in tr.items():
                    for g in gs:
                        s=compose(inv[g[x]],compose(g,t))
                        if self.add(s,i+1):changed=True;break
                    if changed:break
                if changed:break
            if not changed:return passes
            if time.monotonic()-start>180:raise TimeoutError("Schreier closure time bound")

# Test both membership and order on a known small group.
test=Chain(4)
test.add((1,0,2,3));test.add((1,2,3,0));test.close()
assert math.prod(len(t) for _,t,_ in test.levels)==24

plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pal=[bytes.fromhex(o["representative"]) for row in plan["rows"] for o in row["color_orbits"]]
assert len(pal)==24
selected=int(sys.argv[1]) if len(sys.argv)>1 else 0
sites=list(S[0]);opposite=list(S[1]);positions=list(range(24))+opposite
assert len(set(positions))==36
local={v:i for i,v in enumerate(positions)}
center=dict(zip(sites,pal[selected]))
body=bytes(24)+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
assert bytes(body[j] for j in sites)==pal[selected]
physical=[];costs=Counter()
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,h=line.split();p=bytes.fromhex(h);word=[] if w=="-" else [int(c,16) for c in w]
    assert len(word)==int(d) and play(identity,word)==p and p[24:36]==identity[24:36]
    if not all(p[j] in center and center[p[j]]==center[j] for j in sites):continue
    q=tuple(local[p[j]] for j in positions)
    assert sorted(q)==list(range(36))
    physical.append(q);costs[int(d)]+=1
chain=Chain(36)
for p in physical:chain.add(p)
passes=chain.close()
assert all(chain.residue(p)[0]==36 for p in physical)
corner_order=math.prod(len(t) for _,t,_ in chain.levels[:24])
group_order=math.prod(len(t) for _,t,_ in chain.levels)
kernel=[g[24:] for d,g in chain.gens if d>=24]
kernel=[tuple(v-24 for v in g) for g in kernel]
assert all(sorted(g)==list(range(12)) for g in kernel)
assert math.prod(len(t) for _,t,_ in chain.levels[24:])==group_order//corner_order
initial=tuple(body[j] for j in opposite)
seen={initial};queue=deque([initial])
while queue:
    x=queue.popleft()
    for g in kernel:
        y=tuple(map(x.__getitem__,g))
        if y not in seen:seen.add(y);queue.append(y)
assert len(seen)<=369600
out=dict(slice=selected,physical_generators=len(physical),generator_cost_hist=dict(costs),
         strong_generators=len(chain.gens),schreier_passes=passes,
         permutation_group_order=group_order,corner_projection_order=corner_order,
         corner_stabilizer_order=group_order//corner_order,
         opposite_coloring_orbit=len(seen),full_state_orbit=corner_order*len(seen),
         fixed_bucket_population=11520*369600,seconds=time.monotonic()-start,
         scope="Unpriced repetitions of ≤6-turn edge-identity words preserving the named palette, from one physical anchor. No 23-turn guarantee.")
assert out["full_state_orbit"]<=out["fixed_bucket_population"]
(root/f"kernel-orbit-s{selected:02}.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
