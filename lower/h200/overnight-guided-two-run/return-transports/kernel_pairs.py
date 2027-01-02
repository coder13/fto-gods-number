"""Price pure-piece actions from pairs of the frozen edge kernel words."""
from pathlib import Path
from collections import Counter,defaultdict
import json,os,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from global_checker_guard_slice_seeds import S
t=time.monotonic();selected=int(sys.argv[1]) if len(sys.argv)>1 else 0
plan=json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
pals=[bytes.fromhex(o["representative"]) for row in plan["rows"] for o in row["color_orbits"]]
named=dict(zip(S[0],pals[selected]));positions=list(range(24))+list(S[1]);loc={v:i for i,v in enumerate(positions)}
def compose(p,q):return bytes(map(p.__getitem__,q))
def inverse(p):
    r=bytearray(len(p))
    for i,v in enumerate(p):r[v]=i
    return bytes(r)
body=bytes(24)+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
initial=bytes(body[j] for j in S[1])
unit=bytes(range(36));generators={}
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,h=line.split();p=bytes.fromhex(h);d=int(d)
    if not all(p[j] in named and named[p[j]]==named[j] for j in named):continue
    q=bytes(loc[p[j]] for j in positions)
    if q not in generators or d<generators[q]:generators[q]=d
items=[(p,inverse(p),d) for p,d in generators.items()]
def pure(which):
    buckets=defaultdict(list)
    for p,ip,d in items:
        fixed=p[:24] if which=="center" else bytes(initial[p[j]-24] for j in range(24,36))
        buckets[fixed].append((p,ip,d))
    out={unit:0};pairs=0
    for row in buckets.values():
        for p,_,d in row:
            for _,iq,e in row:
                q=compose(p,iq);pairs+=1
                assert (q[:24]==unit[:24] if which=="center" else
                        bytes(initial[q[j]-24] for j in range(24,36))==initial)
                if q not in out or d+e<out[q]:out[q]=d+e
    return out,pairs,len(buckets)
cent,cp,cb=pure("center");corn,kp,kb=pure("corner")
def stats(d,pairs,buckets):
    return dict(distinct=len(d),candidate_pairs=pairs,distinct_fixed_parts=buckets,
                min_cost_hist=dict(sorted(Counter(d.values()).items())))
out=dict(slice=selected,generators=len(items),pure_center=stats(cent,cp,cb),
         pure_corner=stats(corn,kp,kb),seconds=time.monotonic()-t,
         scope="Pairs of existing edge-identity, named-palette-preserving words. Pure corner actions fix the initial opposite coloring, not necessarily its positions. Costs are sums of physical word lengths.")
(root/f"kernel-pairs-s{selected:02}.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out),flush=True)
