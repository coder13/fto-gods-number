"""Exact residuals for all initial H costs in the signed four-turn region."""
from global_checker_line_tile import *
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import sys
base=Path('results/global-checker-line-orbit.json')
ref=json.loads(base.read_bytes())
miss={d:[divmod(i,81) for i,n in enumerate(h.depth) if n>23-d] for d in (13,14,15)}
assert len({t for c,t in miss[13]})==len(miss[13])==32
@lru_cache(None)
def shifted(q,c):
    return h.corner[mul(h.core[q],h.core[c])[:24]]
def delta(x,y):
    return h.corner[mul(inverse(h.core[x]),h.core[y])[:24]]
def path(c,t,w):return h.path(81*c+t)+w
def trial(case):
    w=case['word'];u=play(identity,w)
    assert case['overlap']==0 and len(w)==4 and case['tags']==81*288
    groups=defaultdict(list)
    for a,p in enumerate(h.core):
        x=mul(p,u)
        groups[norm(x)].append((a,h.corner[x[:24]]))
    assert len({line(mul(t,u)) for t in h.trit})==81
    counts=Counter();holes=0;example=None
    for vals in groups.values():
        if len(vals)==1:
            a,_=vals[0]
            for d,n in Counter(h.depth[a*81:(a+1)*81]).items():
                if d<=8:counts['old']+=n
                else:
                    counts['single'+str(d+4)]+=n
                    holes+=n*len(miss[d+4])
            continue
        for t in range(81):
            offers=sorted((4+h.depth[81*a+t],a,q) for a,q in vals)
            d,a,q=offers[0]
            if d<=12:
                counts['old']+=1
                continue
            offsets=[(cost,delta(j,q)) for cost,b,j in offers[1:]]
            assert all(rel for cost,rel in offsets)
            if offsets[0][0]==13:
                # A nonidentity zero-trit offset cannot preserve the
                # unique radius-ten hole on any given trit.
                left=0
                if example is None:
                    _,b,j=offers[1]
                    x,y=path(a,t,w),path(b,t,w)
                    r=h.path(delta(q,j)*81)
                    assert play(solved,x+r)==play(solved,y)
                    for c,z in miss[13]:
                        dest=play(solved,x+h.path(81*c+z))
                        other=y+h.path(81*shifted(delta(j,q),c)+z)
                        assert check(dest,undo(other))==solved
                    example=[x,y,r]
            else:
                left=sum(all(h.depth[81*shifted(rel,c)+z]>23-cost for cost,rel in offsets)
                         for c,z in miss[d])
            counts[('partial' if left else 'filled')+str(d)+str(offers[1][0])]+=1
            holes+=left
    assert sum(counts.values())==81*len(groups) and counts['old']==case['per_copy']
    return dict(w=w,counts=dict(sorted(counts.items())),missing=holes,example=example)
cases=list(map(trial,ref['cases']))
cnt=sum((Counter(r['counts']) for r in cases),Counter())
extra=sum(n for k,n in cnt.items() if k.startswith('filled'))*288
missing=sum(r['missing'] for r in cases)*288
blocks=sum(cnt.values())*288
assert cnt['old']*288==ref['totals']['blocks']
print(json.dumps(dict(source_sha=sha256(base.read_bytes()).hexdigest(),cases=cases,
    counts_before_images=cnt,extra_blocks=extra,complete=extra+cnt['old']*288,
    touched=blocks,holes_in_touched=missing,covered=blocks*933120-missing,
    seconds=perf_counter()-start),indent=2))
