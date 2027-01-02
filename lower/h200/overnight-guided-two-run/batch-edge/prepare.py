"""Freeze a free held-out edge and one named center palette."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project))
from model import solved,group_actions,frames,moves,step
from global_checker_guard_slice_seeds import S,transform,inv
manifest=project/"center-fibers-audit/four-run-body-panel-manifest.json"
named=project/"results/global-checker-guard-selected-slices.json"
r=next(r for r in json.loads(manifest.read_text())["bodies"] if (r["slice"],r["sample"])==(22,0))
n=json.loads(named.read_text())["rows"][0]
assert n["side"]==0
palette=bytes.fromhex(n["color_orbits"][0]["representative"])
assert len(palette)==12
target=bytearray(solved);target[24:36]=bytes.fromhex(r["body"])[:12]
for j,c in zip(S[0],palette):target[j]=c
target=bytes(target)
assert all(sum(target[j]==c for j in S[0])==3 for c in set(palette))
g=group_actions()
for p,c in g:
    assert {step(inv(p),step(m,p)) for m in moves}==set(moves)
    assert {transform(f,p,c) for f in frames}==set(frames)
edge_stab=sum(transform(target,p,c)[24:36]==target[24:36] for p,c in g)
assert edge_stab==1
(root/"body.hex").write_text(target[24:].hex()+"\n")
info=dict(edge_source="frozen panel 22/0",named_slice=0,named_partition=n["partition_index"],
    fixed_side=1,fixed_palette=palette.hex(),fixed_sites=S[0],edge=target[24:36].hex(),
    paired_group=len(g),edge_stabilizer=edge_stab,opposite_palettes=369600,
    corners=11520,population=369600*11520,
    manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
    named_sha256=hashlib.sha256(named.read_bytes()).hexdigest())
(root/"manifest.json").write_text(json.dumps(info,indent=2)+"\n")
print(json.dumps(info))
