"""Check reuse of edge-kernel words across all named palettes and all edges."""
from pathlib import Path
from collections import Counter
import json,os,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from global_checker_guard_slice_seeds import S
t=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
assert len(named)==24
acts=[]
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,p=line.split();p=bytes.fromhex(p)
    assert p[24:36]==bytes(range(24,36))
    acts.append((int(d),w,p))
rows=[];keys=[]
for i,pal in enumerate(named):
    fixed=dict(zip(S[0],pal));selected={}
    for k,(d,w,p) in enumerate(acts):
        if not all(p[j] in fixed and fixed[p[j]]==fixed[j] for j in S[0]):continue
        key=p[:24]+bytes(p[j] for j in S[1])
        if key not in selected or d<selected[key][0]:selected[key]=(d,k)
    keys.append(set(selected))
    hist=Counter(d for d,k in selected.values())
    rows.append(dict(slice=i,actions=len(selected),min_cost_hist=dict(sorted(hist.items()))))
prior={}
for d,gi,w,p,c in (line.split() for line in (root/"actions.tsv").read_text().splitlines()):
    assert gi=="0" and bytes.fromhex(c)==bytes(range(60))
    p=bytes.fromhex(p);key=p[:24]+bytes(p[j] for j in S[1])
    prior[key]=min(prior.get(key,99),int(d))
assert keys[0]==set(prior)
base={}
for d,w,p in acts:
    fixed=dict(zip(S[0],named[0]))
    if all(fixed[p[j]]==fixed[j] for j in S[0]):
        key=p[:24]+bytes(p[j] for j in S[1]);base[key]=min(base.get(key,99),d)
assert base==prior
union=set().union(*keys);common=set.intersection(*keys)
out=dict(scope="Physical edge-identity words ≤6. Filtering by fixed palette is independent of the edge arrangement.",
    full_edge_kernel_actions=len(acts),named_palettes=24,per_slice=rows,
    distinct_corner_free_actions_across_slices=len(union),common_to_all=len(common),
    fixed_slice0_matches_independent_return_search=True,seconds=time.monotonic()-t)
(root/"palette-reuse.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
