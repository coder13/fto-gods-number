"""Check when inversion is well defined on order-six coloured states.

Run python3 -B inverse_six_test.py from lower/h200. For the 11876-case
queue, 302 cases give one inverse colouring, comprising 190 self-matches
and 56 disjoint pairs. The remaining 11574 each admit at least 162
inverse colourings. They all share a corner and edge projection, and
at most 48 states in any symmetry orbit can share an edge projection:
each of the 48 site actions determines at most one edge recolouring,
and the edge labels determine the entire recolouring for that action.
Thus there is no further unconditional pairing from inverting a labelled
lift. An actual solution can still be reversed and checked for new hits.

For links=partners(queue), use j,v=transfer(queue,i,w,links[i]) after
finding a solution w of a linked case i. Run order_six.audit on every
derived word before counting it. The long test words here only check the
transport identity and do not establish any distance bound.
"""
from collections import Counter
from functools import cache
from math import factorial,prod
from model import (corner_tree,frames,group_actions,identity,moves,play,require,
                   rotations,solved,step,undo)
from symmetric import orbit


@cache
def inverse_corners():
    paths={solved[:24]:identity[:24]}
    for r,v in corner_tree().items():
        if v: paths[r]=play(paths[v[0]]+identity[24:],v[1])[:24]
    return {r:bytes(solved[p.index(i)] for i in range(24)) for r,p in paths.items()}


PALETTES=[{solved[i] for i in orbit(j)} for j in (36,45)]


def options(x):
    # Each original colour triple can be permuted among three sites
    # in the inverse. If all four triples have distinct entries, exactly
    # half the permutations are even. Otherwise a repeated entry fixes parity.
    cells=Counter(zip(solved[36:],x[36:]))
    sizes=[6**4//prod(factorial(v) for (a,j),v in cells.items() if j in part)
           for part in PALETTES]
    return prod(v//2 if v==6**4 else v for v in sizes)


def inverted(x):
    # Here every triple has just one colour. Inverse colours are independent
    # of the labels assigned to indistinguishable copies.
    require(options(x)==1,'inverse depends on lift')
    ct=dict(zip(x[36:],solved[36:]))
    return (inverse_corners()[x[:24]]+bytes(x.index(i) for i in range(24,36))+
            bytes(ct[i] for i in solved[36:]))


@cache
def conjugate(p):
    inv=bytes(p.index(i) for i in identity)
    return tuple(moves.index(step(inv,step(m,p))) for m in moves)


def partners(queue):
    # Inputs must be unique representatives of orbits under the 576 actions.
    lookup={x:i for i,x in enumerate(queue)}
    matches={}
    for i,x in enumerate(queue):
        if options(x)!=1: continue
        y=inverted(x)
        require(inverted(y)==x,'inverse twice')
        for p,c in group_actions():
            j=lookup.get(step(c,step(y,p)))
            if j is not None:
                matches[i]=(j,p)
                break
    require(all(matches[j][0]==i for i,(j,p) in matches.items()),'nonreciprocal inverse')
    return matches


def transfer(queue,i,w,match):
    # x w = S R. For monochromatic triples inv(x) = S w inv(R).
    # It is solved by R inv(w) inv(R). Pull through the destination action.
    j,p=match
    r=rotations[frames.index(play(queue[i],w))]
    inv_r=bytes(r.index(k) for k in identity)
    require(step(play(solved,w),inv_r)==inverted(queue[i]),'wrong inverse')
    rename=conjugate(step(inv_r,p))
    v=[rename[m] for m in undo(w)]
    require(len(v)==len(w) and play(queue[j],v) in frames,'bad transfer')
    return j,v


if __name__=='__main__':
    from order_six import targets
    from model import witness
    from symmetric import realize
    from run import parse
    q=targets()
    print('inverse colourings',sorted(Counter(map(options,q)).items()),flush=True)
    links=partners(q)
    print('linked',len(links),'fixed',sum(i==j for i,(j,p) in links.items()),
          'pairs',sum(i<j for i,(j,p) in links.items()),flush=True)
    require(len(q)==11876 and len(links)==302 and
            sum(i<j for i,(j,p) in links.items())==56,'unexpected pairing count')
    require(min(n for n in map(options,q) if n>1)==162,'inverse multiplicity')
    endings=[witness(parse(realize(y)),y[:24]) for y in frames]
    for i,(j,p) in links.items():
        if i>=j:continue
        w=undo(witness(parse(realize(q[i])),q[i][:24]))
        for v in endings:transfer(q,i,w+v,(j,p))
    print('all 56 distinct transfers checked in 12 frames using long legal words')
