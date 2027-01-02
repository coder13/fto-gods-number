"""Small exact reference for TwistBall. No downloaded data or external solver.

Use one breadth-first search modulo the 576 actions. The compact filter is
deliberately tiny so the exception-replay path is exercised. This is a CPU
reference for small radii, not a depth-23 certificate.
"""
import argparse
from functools import lru_cache
from itertools import product
from model import frames,group_actions,identity,moves,play,require,solved,step
from twist_blocks import TWIST
from twist_middle import orientation_scores

scores=orientation_scores()

D=bytes(i^2 for i in range(24))+identity[24:]
A=group_actions()
BY_SITE={}
for p,c in A:
    BY_SITE.setdefault(p,{})[c.index(24)]=c+bytes(196)
require(len(BY_SITE)==48 and all(len(t)==12 for t in BY_SITE.values()),'action split')
require(step(solved,D)==TWIST and all(step(m,D)==step(D,m) for m in moves),'flip')


@lru_cache(250000)
def edge(b):
    # The lexicographically least edge image starts with 24. For each
    # site action this determines the only permissible colour action.
    x=bytes(24)+b
    best=bytes([255])
    for p,colors in BY_SITE.items():
        c=colors[x[p[24]]]
        e=step(x,p[24:36]).translate(c)
        if e<best: best,idx=e,[]
        if e==best: idx.append((p,c))
    return best,idx


def key(x):
    _,tied=edge(x[24:36])
    return min(step(x,p).translate(c) for p,c in tied)


def brute(x):
    return min((z[24:36],z) for p,c in A for z in [step(c,step(x,p))])[1]


def ball(d):
    seen=front={key(solved)}
    sizes=[1]
    for _ in range(d):
        front={key(step(x,m)) for x in front for m in moves}-seen
        seen=seen|front
        sizes.append(len(front))
    return seen,sizes


def queries(rows,oriented):
    for x in rows:
        y=step(x,D)
        yield key(y)
        if oriented: v=scores(x)
        for i,m in enumerate(moves):
            if oriented and v[i]>v[i^8]: continue
            yield key(step(y,m))


def screen(rows,bits,oriented):
    # The bits are only a superset. Store a full key for every possible
    # intersection, even when multiple keys map to the same bit.
    def slot(x):
        h=0
        for c in x:h=(31*h+c)&0xffffffffffffffff
        return (h^(h>>32))%bits
    bitmap=bytearray(bits)
    for x in rows:bitmap[slot(x)]=1
    exceptions=set()
    count=0
    for y in queries(rows,oriented):
        count+=1
        if bitmap[slot(y)]:exceptions.add(y)
    hits={x for x in rows if x in exceptions}
    require(all(bitmap[slot(x)] and x not in exceptions for x in rows-hits),'unsafe')
    return count,exceptions,hits


def main(d):
    rows,sizes=ball(d)
    require(all(key(g)==key(solved) for g in frames),'frame coverage')
    require(all(key(x)==brute(x) for x in sorted(rows)[:64]),'transport ties')
    if d<=3:
        full={key(play(solved,w)) for k in range(d+1) for w in product(range(16),repeat=k)}
        require(rows==full,'raw search mismatch')
    # Compare the ordered edge test with exhaustive two-way queries.
    # All bits coincide in this second run, forcing exact fallbacks.
    n,exc,hits=screen(rows,16*len(rows),True)
    total,all_exc,all_hits=screen(rows,1,False)
    require(bool(hits)==bool(all_hits),'lost crossing')
    require(not hits and not all_hits,'unexpected short twist crossing')
    # Seed a real crossing via the midpoint of the 24-turn witness.
    # Include its two endpoints so the test also exercises a nonempty
    # one-turn intersection, independently of the chosen orientation.
    from run import parse
    mid=play(solved,parse('0579e38d9cf9'))
    require(key(mid)==key(step(mid,D)) and screen({key(mid)},1,True)[2],
            'symmetric midpoint missing')
    # Move two turns away from that fixed point for the one-turn test.
    mid=play(mid,[3,6])
    right=step(step(mid,D),moves[4])
    pair={key(mid),key(right)}
    require(not {key(step(s,D)) for s in pair}&pair,'trivial seeded intersection')
    require(screen(pair,1,True)[2] and screen(pair,1,False)[2],'lost positive control')
    if d==3:
        trial=rows|pair|{key(play(solved,parse('0579e38d9cf9')))}
        for orient in (False,True):
            reference=set(queries(trial,orient))
            for bits in (1,5,71,1543):
                _,exceptions,found=screen(trial,bits,orient)
                require(found==trial&reference,'wrong filtered intersection')
                if bits==1:require(exceptions==reference,'lost collision')
    print('radius',d,'layers',sizes,'total',len(rows),'all probes',total,
          'ordered probes',n,'exact exceptions',len(exc),'crossing found',bool(hits))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('radius',type=int,choices=range(6),default=3,nargs='?')
    main(p.parse_args().radius)
