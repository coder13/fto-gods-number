"""Minimum full palette lines needed for paired-symmetry coverage."""
from global_checker_target_burnside import AS,BS,fixed_centres,fixed_edges,Canonical,N,solved,load_edges
from collections import Counter
import sys,json
from pathlib import Path
from time import perf_counter
t=perf_counter()
can=Canonical()
def side_fixed(p,c,sites):
    q=bytearray(range(60));r=q.copy()
    for i in sites:
        q[i]=p[i];r[solved[i]]=c[solved[i]]
    f=fixed_centres(bytes(q),bytes(r))
    assert f%N==0
    return f//N
fixed={}
for i,(p,c) in enumerate(can.group):
    if p[next(iter(AS))] in AS:
        a,b=[side_fixed(p,c,s) for s in (AS,BS)]
        assert a*b==fixed_centres(p,c)
        fixed[i]=a,b
assert len(fixed)==288
hist=Counter()
for e,h in load_edges(Path(sys.argv[1])):
    if h==1:
        hist[1,False,N,N]+=1
        continue
    x=solved[:24]+e+solved[36:]
    group=[i for i,(get,c) in enumerate(can.edge) if bytes(get(x)).translate(c)==e]
    k=[i for i in group if i in fixed]
    assert len(group)==h and h in (len(k),2*len(k))
    a,b=(sum(fixed[i][j] for i in k) for j in range(2))
    swap=h!=len(k)
    assert not (a%len(k) or b%len(k)) and (not swap or a==b)
    hist[h,swap,*sorted((a//len(k),b//len(k)))]+=1
lines=sum(a*v for (h,s,a,b),v in hist.items())
all_lines=sum((a if s else a+b)*v for (h,s,a,b),v in hist.items())
independent=sum(fixed_edges(*can.group[i])*sum(fixed[i]) for i in fixed)
assert independent==576*all_lines
print(json.dumps(dict(edges=sum(hist.values()),swaps=sum(v for (h,s,a,b),v in hist.items() if s),
    total_lines=all_lines,minimum=lines,free=hist[1,False,N,N]*N,seconds=perf_counter()-t,
    histogram=[[*k,v] for k,v in sorted(hist.items())]),indent=2))
