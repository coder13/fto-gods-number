"""Translate one edge cluster into disjoint left cosets of the B trits."""
from collections import Counter, defaultdict
from operator import itemgetter
from pathlib import Path
from global_checker_batch_generate import entry, BF
from global_checker_cells import HIST
from model import moves, frames, play, step, identity
from itertools import accumulate

def layers(limit, trits):
    # A left trit rotates output labels on a disjoint triple of edges.
    # Normalize by mapping the first occurrence of each triple to its least
    # member. This is equivariant under subsequent right multiplication.
    triples=[]
    for f in BF:
        p=moves[f]
        i=next(j for j in range(24,36) if p[j]!=j)
        triples.append((i,p[i],p[p[i]]))
    assert sorted(sum(triples,()))==list(range(24,36))
    for f,t in zip(BF,triples):
        assert all(moves[f][j]==j for j in range(24,36) if j not in t)
    rel={x:(t,i) for t in triples for i,x in enumerate(t)}
    def key(edge):
        lab={}
        for x in edge:
            if x not in lab:
                t,i=rel[x]
                for j in range(3):lab[t[(i+j)%3]]=t[j]
        return bytes(map(lab.get,edge))
    right=[itemgetter(*(i-24 for i in m[24:36])) for m in moves]
    front={key(identity[24:36])}; seen=set(front)
    counts=[1]
    for d in range(1,limit+1):
        front={key(m(e)) for e in front for m in right}-seen
        seen.update(front)
        counts.append(len(front))
        if d<=2:
            # Independent physical union, all 81 initial trits and all
            # unpruned tails, including cancellations and repeated faces.
            from itertools import product
            raw={play(t,w)[24:36] for t in trits for w in product(range(16),repeat=d)}
            raw.update(t[24:36] for t in trits)
            assert len(raw)==81*len(seen) and {key(e) for e in raw}==seen
    return counts

def audit(core,trits,balls,relative,coordinate,paired=False,repeat=False):
    from global_checker_multi_arrival_masks import translate
    p=Path(__file__).parent/'results/family-wave/mixed-aligned/receipts.tsv.paths'
    get=[itemgetter(*m[24:36]) for m in trits]
    back={step(frames[0],m)[:24]:bytes(m.index(j) for j in identity) for m in core}
    groups=defaultdict(dict)
    sources={}
    for line in p.read_text().splitlines():
        t,v,u,w,h=line.split()
        f,x=entry(t,v);g,y=entry(u,w)
        state=play(frames[f],x)
        route=tuple(int(a,16) for a in h)
        assert len(x)==len(y)==13 and play(state,route)==play(frames[g],y)
        assert all(m%8 in BF for m in route)
        k,i=min((getter(state),i) for i,getter in enumerate(get))
        norm=step(step(state,trits[i]),back[state[:24]])
        assert tuple(norm[24:36])==k and norm[:24]==frames[0][:24]
        assert norm[36:] not in groups[k]
        groups[k][norm[36:]]=route
        if repeat:sources[k,norm[36:]]=state
    k=min(groups,key=lambda k:(-len(groups[k]),k))
    if repeat:
        from os import getenv
        if repeat in ("--ceiling","--grid"):
            from global_checker_repeat_ceiling import audit as saturation
            from global_checker_orbit_tiling import cost_limit
            if repeat=="--ceiling":cost_limit(balls)
            return saturation(core,trits,[sources[k,c] for c in groups[k]],balls,list(groups[k].values()),grid=repeat=="--grid")
        if repeat=="--many":
            from global_checker_repeat_many import audit as many
            return many(core,trits,balls,[sources[k,c] for c in groups[k]],getenv("FTO_REPEAT_STATE"))
        from global_checker_repeat_exact import audit as repeated
        return repeated(core,trits,balls,k,[sources[k,c] for c in groups[k]],getenv("FTO_REPEAT_STATE"))
    routes=Counter(groups[k].values())
    counts=layers(5,trits)
    volumes=[0]*(11 if paired else len(counts))
    volume={}
    for route,n in routes.items():
        volume[route]=[]
        c,t=coordinate(play(identity,route))
        dest=[relative(c,j) for j in range(len(core))]
        for d in range(len(volumes)):
            b=balls[10-d]
            volume[route].append(sum((row | translate(b[dest[j]],t)).bit_count() for j,row in enumerate(b)))
            volumes[d]+=n*volume[route][-1]
    assert volumes[0]==len(groups[k])*sum(HIST)
    print("Cluster",bytes(k).hex(),"blocks",len(groups[k]),"routes",len(routes))
    print("Cosets",counts,"volumes",volumes,"disjoint cumulative",list(accumulate(n*v for n,v in zip(counts,volumes))))
    if paired:
        from global_checker_tail_pair import audit as pair_audit
        pair_audit(groups,k,trits,volume,counts)
