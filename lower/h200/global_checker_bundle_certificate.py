"""Export compact orbit-price histograms for kernel arithmetic checks."""
from collections import Counter
from itertools import accumulate
from pathlib import Path
from global_checker_route import End,A,B_SITES
from global_checker_cells import HIST
from model import solved
import json
h=End(A)
def mul(a,b):return b.translate(a+bytes(196))
def palette(s):return tuple(s[j] for j in B_SITES)
C=[g for g in h.core if len(set(zip(palette(solved),palette(mul(solved,g)))))==4]
assert len(C)==12
parts={tuple(sorted(h.corner[mul(g,c)[:24]] for g in C)) for c in h.core}
assert len(parts)==960 and len(set(i for p in parts for i in p))==11520
r=json.loads(Path('results/global-checker-line-bundle.json').read_text())
ball=list(accumulate(HIST))
out=[]
for net,name in [(False,'normal'),(True,'selective')]:
    for d,row in enumerate(r[name]):
        n,q,t,deficit,paid,*_=row
        w=[ball[min(11,23-d-i)] for i in range(12)]
        if net:w=[max(0,10*x-ball[-1]) for x in w]
        p=[sum(w[h.depth[81*c+a]] for a in range(81)) for c in range(11520)]
        hist=Counter(sum(p[c] for c in orbit) for orbit in parts)
        assert sum(hist.values())==960
        assert sum(max(0,t-v)*count for v,count in hist.items())==deficit
        assert q*t-n*deficit==paid
        out.append(dict(kind=name,depth=d,n=n,q=q,t=t,deficit=deficit,paid=paid,
                        histogram=sorted(hist.items())))
Path('results/global-checker-bundle-prices.json').write_text(json.dumps(out,indent=2)+'\n')
print('Exported',len(out),'price certificates')
