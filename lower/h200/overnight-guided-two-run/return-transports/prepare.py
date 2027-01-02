"""Export paired symmetries that restore the fixed edge without swapping center sides."""
from pathlib import Path
import json,sys,os
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import group_actions,solved
from global_checker_guard_slice_seeds import S,transform,inv
body=bytes(24)+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
rows=[]
for i,(p,c) in enumerate(group_actions()):
    if not all(p[j] in S[0] for j in S[0]):continue
    before=transform(body,inv(p),inv(c))
    assert transform(before,p,c)[24:36]==body[24:36]
    rows.append((i,before[24:36],p,c))
assert len(rows)==288 and len({e for _,e,_,_ in rows})==288
with (root/"sym.bin").open("wb") as f:
    for i,e,p,c in rows:f.write(i.to_bytes(2,"little")+e+p+c)
print("exported",len(rows),"edge requirements")
