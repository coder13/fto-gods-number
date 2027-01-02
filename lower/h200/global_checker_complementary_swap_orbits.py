"""Compress all ≤2-tail swapped-turn templates by paired B symmetries."""
from collections import Counter
from time import monotonic
import json

from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from global_checker_complementary_triple import ball
from model import group_actions,identity,moves


def ordered(a,b,h):
    return (a,b,h) if a<b else (b,a,inv(h))


def main():
    start=monotonic()
    end=End(B)
    ci={p[:24]:i for i,p in enumerate(end.core)}
    ti={p[24:36]:i for i,p in enumerate(end.trit)}
    misses=[mul(end.core[c],end.trit[t]) for c in range(11520) for t in range(81)
            if end.depth[81*c+t]>10]
    bad={mul(y,inv(x)) for x in misses for y in misses}
    assert len(bad)==145
    templates={}
    tails=ball(identity,2)
    for m,pm in enumerate(moves):
        for n,pn in enumerate(moves):
            if m%8==n%8 or mul(pm,pn)==mul(pn,pm):continue
            for t,w in tails.items():
                a=mul(mul(pm,pn),t); b=mul(mul(pn,pm),t)
                h0=mul(inv(a),b)
                c,j=ci.get(h0[:24]),ti.get(h0[24:36])
                if c is None or j is None:continue
                h=mul(end.core[c],end.trit[j])
                delta=mul(a,mul(h,inv(b)))
                support=[i for i in range(60) if delta[i]!=i]
                if len(support)!=3 or min(support)<36 or h in bad:continue
                key=ordered(a,b,h)
                word=(m,n)+w if a<b else (n,m)+w
                if key not in templates or len(word)<len(templates[key]):
                    templates[key]=word
    acts=[]
    for p,c in group_actions():
        pi=inv(p)
        ren=[moves.index(mul(pi,mul(m,p))) for m in moves]
        if {ren[f]%8 for f in B}==set(B):acts.append((p,pi))
    assert len(acts)==288
    pending=set(templates)
    orbits=[]
    while pending:
        a,b,h=min(pending)
        orbit={ordered(mul(pi,mul(a,p)),mul(pi,mul(b,p)),mul(pi,mul(h,p)))
               for p,pi in acts}
        assert orbit<=pending
        pending-=orbit
        word=templates[a,b,h]
        delta=mul(a,mul(h,inv(b)))
        support=[i for i in range(60) if delta[i]!=i]
        orbits.append(dict(size=len(orbit),tail_length=len(word)-2,
                           word=list(word),offset=h.hex(),support=support))
    return dict(templates=len(templates),orbits=len(orbits),
        orbit_sizes=dict(Counter(r['size'] for r in orbits)),
        representatives=sorted(orbits,key=lambda r:(r['tail_length'],r['word'])),
        seconds=round(monotonic()-start,3),
        scope='Exact symmetry partition of unordered swapped-turn templates with '
              '≤2 labelled tail moves, a center 3-cycle discrepancy and a '
              '10/10-safe B offset. Not a state-coverage union.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
