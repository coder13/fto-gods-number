"""Dual-replay sampled full physical words and check the projected targets."""
from pathlib import Path
import json,math,os,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import frames,play,undo
from extend23 import check
from global_checker_guard_slice_seeds import S
start=time.monotonic()
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pal=[bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
def rank(edge):
    rem=list(range(12));value=parity=0
    for i,v in enumerate(edge):
        k=rem.index(v-24);value+=k*math.factorial(11-i);parity^=k&1;rem.pop(k)
    assert not parity
    return value//2
targets=[tuple(map(int,l.split())) for l in (root/"body-targets10.tsv").read_text().splitlines()]
seen=set()
for line in (root/"body-witnesses10.tsv").read_text().splitlines():
    s,r,d,fr,w=line.split();s,r,d,fr=map(int,(s,r,d,fr))
    u=[int(c,16) for c in w];assert len(u)==d
    x=play(frames[fr],u)
    assert rank(x[24:36])==r and bytes(x[j] for j in S[0])==pal[s]
    check(x,undo(u),10)
    assert (s,r,d) not in seen;seen.add((s,r,d))
assert seen==set(targets)
out=dict(dual_replayed=len(seen),slices=len({s for s,r,d in seen}),
         scope="Projected heads only. Physical witnesses do not fix corners or opposite centers.",
         seconds=time.monotonic()-start)
(root/"body-witness10-verification.json").write_text(json.dumps(out,indent=2)+"\n")
print(out)
