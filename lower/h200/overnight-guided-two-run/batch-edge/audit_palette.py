"""Check the actual fixed palette, separately from the opposite palette."""
from pathlib import Path
import json,sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
p=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(p),str(p/"center-fibers-audit")]
from model import group_actions
from global_checker_guard_slice_seeds import S,transform
from benchmark_edge_orbits import fixed_even
body=bytes(24)+bytes.fromhex((root/"body.hex").read_text())
manifest=json.loads((root/"manifest.json").read_text())
assert list(S[0])==manifest["fixed_sites"]
assert bytes(body[j] for j in S[0]).hex()==manifest["fixed_palette"]
rows=[]
for side,sites in enumerate(S):
    palette=bytes(body[j] for j in sites)
    h=[(p,c) for p,c in group_actions() if p[sites[0]] in sites and
       bytes(c[body[p[j]]] for j in sites)==palette]
    images={transform(body,p,c)[24:36] for p,c in h}
    counts=[fixed_even(tuple(p[i]-24 for i in range(24,36)),
                       tuple(c[i]-24 for i in range(24,36))) for p,c in h]
    assert sum(counts)%len(h)==0
    rows.append(dict(side=side,sites=sites,palette=palette.hex(),stabilizer=len(h),
                     edge_images=len(images),edge_orbits=sum(counts)//len(h)))
report=dict(actual_fixed_side=0,rows=rows,
    scope="Edge-bucket orbits within each specified fixed palette. The two palettes differ.")
(root/"palette-orbit-audit.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
