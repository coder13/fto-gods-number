"""Factor complete H U H products by an 81-bit trit mask per active key."""
from global_checker_route import End,A,B,B_SITES
from model import solved,play,identity,undo
from extend23 import inverse,check
from itertools import permutations
from collections import Counter,defaultdict
from operator import itemgetter
from time import perf_counter
from random import Random
import json
assert __debug__
start=perf_counter()
h=End(B)
assert max(h.depth)==11
active=itemgetter(*(j for j in range(36,60) if j not in B_SITES))
fixed=itemgetter(*range(24,36),*B_SITES)
def mul(a,b):return b.translate(a+bytes(196))
def colour(p):return p.translate(solved+bytes(196))
def norm(p):
    c=h.corner[p[:24]]
    return bytes(active(colour(mul(p,inverse(h.core[c])))))
def line(p):
    return min(bytes(fixed(colour(mul(p,t)))) for t in h.trit)
assert len({t[24:36] for t in h.trit})==81
assert all(bytes(active(t))==bytes(active(identity)) and t[:24]==identity[:24] for t in h.trit)
assert all(fixed(c)==fixed(identity) for c in h.core)
masks={d:[sum(1<<t for t in range(81) if h.depth[81*c+t]<=12-d)
          for c in range(11520)] for d in range(1,6)}
setup=perf_counter()-start
rng=Random(813)
def batch(words):
    t0=perf_counter()
    raw=0
    for w in words:
        u=play(identity,w)
        keys=defaultdict(int)
        for c,mask in enumerate(masks[len(w)]):
            if mask:
                keys[norm(mul(h.core[c],u))]|=mask
                raw+=mask.bit_count()
        tags=[line(mul(t,u)) for t in h.trit]
        yield w,keys,tags,raw,t0
def run(words):
    out=list(batch(words))
    _,_,_,raw,t0=out[-1]
    # A fixed tag with several (middle,trit) sources needs one union.
    # Group tags with the same set of middle indices into disjoint slices.
    groups=defaultdict(list)
    for i,(_,_,tags,_,_) in enumerate(out):
        for t,tag in enumerate(tags):groups[tag].append((i,t))
    channels=defaultdict(list)
    for tag,r in groups.items():channels[tuple(sorted(set(i for i,t in r)))].append((tag,r))
    count=0;hist=Counter();before=0
    for indices,entries in channels.items():
        translate={}
        for j,(_,rs) in enumerate(entries):
            for i,t in rs:translate[i,t]=translate.get((i,t),0)|(1<<j)
        union=defaultdict(int)
        for i in indices:
            mapping=[(1<<t,v) for (a,t),v in translate.items() if a==i]
            cache={}
            for k,mask in out[i][1].items():
                if mask not in cache:
                    b=0
                    for flag,v in mapping:
                        if mask&flag:b|=v
                    cache[mask]=b
                b=cache[mask]
                before+=b.bit_count()
                union[k]|=b
        for v in union.values():
            if v:hist[v.bit_count()]+=1;count+=v.bit_count()
    elapsed=perf_counter()-t0
    tests=0
    for i,(w,keys,tags,_,_) in enumerate(out):
        for _ in range(8):
            c=rng.randrange(11520)
            while not masks[len(w)][c]:c=rng.randrange(11520)
            t=rng.choice([t for t in range(81) if masks[len(w)][c]>>t&1])
            path=h.path(c*81+t)+list(w)+h.path(rng.randrange(933120))
            p=play(identity,path)
            assert line(p)==tags[t] and keys[norm(p)]>>t&1
            assert check(colour(p),undo(path))==solved
            tests+=1
    return dict(words=[''.join(format(a,'x') for a in w) for w in words],heads=raw,
        tags=len(groups),channels=len(channels),active_records=sum(len(r[1]) for r in out),
        overlap=before-count,blocks=count,holes_in_touched_tags=369600*len(groups)-count,
        positions=count*933120,seconds=elapsed,controls=tests)
if __name__=="__main__":
    cases=[run(list(permutations(A[:d]))) for d in range(1,5)]
    print(json.dumps(dict(setup=setup,cases=cases,total=perf_counter()-start),indent=2))
