"""Price short two-loop corrections that fix one projection pointwise."""
from pathlib import Path
from collections import defaultdict,Counter
import json,time
root=Path(__file__).resolve().parent
t=time.monotonic()
sites=[j for f in (0,1,2,5) for j in range(36+3*f,39+3*f)]
identity24=bytes(range(24));identity12=bytes(range(12))
def compose(a,b):return bytes(a[i] for i in b)
def inverse(a):
    out=bytearray(len(a))
    for i,v in enumerate(a):out[v]=i
    return bytes(out)
acts={}
for line in (root/"actions.tsv").read_text().splitlines():
    d,gi,w,p,c=line.split();d=int(d);p=bytes.fromhex(p);c=bytes.fromhex(c)
    assert int(gi)==0 and c==bytes(range(60))
    corner=p[:24];free=bytes(sites.index(p[j]) for j in sites)
    k=(corner,free)
    if k not in acts or d<acts[k]:acts[k]=d
by_corner=defaultdict(list);by_free=defaultdict(list)
for (c,f),d in acts.items():
    by_corner[c].append((f,d));by_free[f].append((c,d))
kc={};kf={}
for (c,f),d in acts.items():
    for c2,d2 in by_free[inverse(f)]:
        k=compose(c,c2);v=d+d2
        if k!=identity24 and (k not in kc or v<kc[k]):kc[k]=v
    for f2,d2 in by_corner[inverse(c)]:
        k=compose(f,f2);v=d+d2
        if k!=identity12 and (k not in kf or v<kf[k]):kf[k]=v
report=dict(scope="Two composed ≤6-turn loops fixing the edge and named palette; kernels fix the other projection pointwise. Prices are sums of explicit loop lengths.",
    actions=len(acts),distinct_corner_permutations=len(by_corner),distinct_free_permutations=len(by_free),
    corner_only=dict(count=len(kc),cost_hist=dict(sorted(Counter(kc.values()).items()))),
    free_only=dict(count=len(kf),cost_hist=dict(sorted(Counter(kf.values()).items()))),
    seconds=time.monotonic()-t)
(root/"kernel-audit.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report),flush=True)
