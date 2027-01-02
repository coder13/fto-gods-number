"""Replay priced center-only paths with both move implementations."""
from pathlib import Path
import json,os,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import solved,play,undo
from extend23 import check
from global_checker_guard_slice_seeds import S
start=time.monotonic()
body=solved[:24]+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
colors=sorted(set(body[j] for j in S[1]))
enc=lambda x:sum(colors.index(x[j])<<(2*k) for k,j in enumerate(S[1]))
n=0
for line in (root/"pure-center-witnesses.tsv").read_text().splitlines():
    parts=line.split();code,cost=map(int,parts[:2]);w=[int(c,16) for c in parts[2]] if len(parts)>2 else []
    assert len(w)==cost
    x=play(body,w)
    assert x[:36]==body[:36] and all(x[j]==body[j] for j in S[0]) and enc(x)==code
    check(play(solved,w),undo(w),cost)
    n+=1
out=dict(dual_replayed=n,seconds=time.monotonic()-start,
         scope="Relative center-only paths from the fixed body. Anchor distance is not included.")
(root/"pure-centers-verification.json").write_text(json.dumps(out,indent=2)+"\n")
print(out)
