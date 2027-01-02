"""Weighted necessary capacity tests for canonical two-exit list schedules."""
import csv,json,sys,hashlib
from pathlib import Path
from itertools import islice
from collections import Counter

def ceiling(weights,gaps,offers,cost,eligible,unit=11520):
    target=sum(a*b for a,b in zip(weights,gaps))
    prices=Counter()
    for w,inc in zip(weights,offers):
        if w:
            for i,n in inc.items():prices[i]+=w*n*unit
    data=[(p,cost[i][0]) for i,p in prices.items() if i in eligible]
    mass=0
    for j,v in enumerate(sorted((p*n for p,n in data),reverse=True),1):
        mass+=v
        if mass>=target:break
    assert mass>=target
    remaining=target;tokens=0
    for p,n in sorted(data,reverse=True):
        take=min(n,(remaining+p-1)//p)
        tokens+=take;remaining-=take*p
        if remaining<=0:break
    return dict(weights=weights,lists=j,before=mass-v,required=target,through=mass,tokens=tokens)

def verify_inputs(root):
    if not __debug__:raise RuntimeError("Enable assertions")
    pinned={'priority.csv':'4d41d3e83d67dfebefd18dd07a5326fe53eb7207a7ef5dda1bf0e705debfc27a',
            'all.txt':'b0887872668aa5ef428e2211710169c5fba9759b3c892328481ed2b407ca89ae',
            'back.csv':'f3f3e73087f11247faf11890f6184f13dc3a24f6f84a6616a1611580d7008672'}
    for file,digest in pinned.items():
        assert hashlib.sha256((root/file).read_bytes()).hexdigest()==digest
def main(root):
    verify_inputs(root)
    with (root/'priority.csv').open() as f:rows=list(islice(csv.DictReader(f),13))
    ids=[int(r['id']) for r in rows]
    gaps=[int(r['deficit']) for r in rows]
    counts={i:Counter() for i in ids}
    with (root/'back.csv').open() as f:
        next(f)
        for line in f:
            i,d,_=line.split(',',2)
            counts[int(d)][int(i)]+=1
    offers=list(counts.values())
    cost={i:(n,h) for i,n,h in (map(int,l.split()) for l in (root/'all.txt').open())}
    eligible={i for i,(n,h) in cost.items() if n<=32000000 and h<=2}
    assert all(set(c)<=cost.keys() for c in offers)
    assert len(cost)==416888 and len(eligible)==383243
    assert sum(map(lambda c:sum(c.values()),offers))==849060
    control=ceiling([1]*3+[0]*10,gaps,offers,cost,eligible)
    assert control['lists']==70 and control['tokens']==1477098112
    out=dict(ids=ids,control=control)
    for name,bank in [('eligible',eligible),('all',set(cost))]:
        out[name]=[ceiling(w,gaps,offers,cost,bank) for w in (
            # Frozen test directions found by multiplicative reweighting.
            # Only the full integer check below is used as evidence.
            [13569,43710,30086,17504,9767,4146,1793,100000,33420,47804,31268,1164,51786],
            [29294,30226,42605,12525,2662,350,3040,100000,30613,76441,35338,7264,60683],
            [1]*13,[int(r['mass']) for r in rows],[1 if int(r['mass'])==48 else 0 for r in rows])]
    print(json.dumps(out,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]))
