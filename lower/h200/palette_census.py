"""Count shared searches ignoring palette names, without identifying distances.

A key is an even edge permutation plus one unlabelled partition per
centre palette, modulo native symmetries. A key with trivial stabilizer
can represent 576 distinct bodies with 11,520 corners apiece.
"""
from collections import Counter
from functools import cache
from itertools import combinations, permutations
from math import factorial
import json
from body_census import A,B,cycles,fixed_edges,fixed_centres
from model import group_actions, require,step


def partitions(indices):
    if not indices:
        yield ()
        return
    x=indices[0]
    for y,z in combinations(indices[1:],2):
        for rest in partitions(tuple(i for i in indices[1:] if i not in (y,z))):
            yield ((x,y,z),)+rest


@cache
def fixed(lengths):
    """Direct enumeration and independent cycle count with unnamed triples."""
    p=[]
    for n in lengths:
        i=len(p)
        p.extend([*range(i+1,i+n),i])
    total=0
    for part in partitions(tuple(range(12))):
        blocks=set(part)
        total+=all(tuple(sorted(p[i] for i in b)) in blocks for b in part)
    # Every invariant partition with named triples induces exactly one
    # permutation of the four names. Average over the 24 possible maps.
    mass=0
    for c in permutations(range(4)):
        dp={(0,0,0,0):1}
        for n in lengths:
            d=Counter()
            for i in range(4):
                w=[0]*4
                j=i
                for _ in range(n):
                    w[j]+=1
                    j=c[j]
                if i!=j:continue
                for x,m in dp.items():
                    z=tuple(a+b for a,b in zip(w,x))
                    if max(z)<=3:d[z]+=m
            dp=d
        mass+=dp.get((3,3,3,3),0)
    require(total*24==mass,'partition counts disagree')
    return total


def pattern_count(p):
    def f(perm,palette):
        return fixed(tuple(map(len,cycles(perm,palette))))
    image={p[i] for i in A}
    require(image==A or image==B,'palette split')
    return f(p,A)*f(p,B) if image==A else f(step(p,p),A)


def census():
    require(__debug__,'check with assertions enabled')
    actions=group_actions()
    require(len(actions)==576,'ordinary action count')
    total=edges=bodies=centres=0
    for p,c in actions:
        e=fixed_edges(p,c)
        z=pattern_count(p)
        edges+=e
        total+=e*z
        bodies+=e*fixed_centres(p,c)
        centres+=z
    require(all(n%576==0 for n in [edges,total,bodies,centres]),'Burnside remainder')
    require(edges//576==416888 and bodies//576==56_800_010_473_823_856,'ordinary census')
    patterns=factorial(12)//(factorial(3)**4*factorial(4))
    require(patterns==fixed((1,)*12)==15400,'identity count')
    distinct=total//576
    ordinary=bodies//576
    require(distinct<=ordinary<=576*distinct,'palette multiplicity bound')
    # Every shortfall from 576 marks at most one non-full batch per unit.
    shortfall=distinct*576-ordinary
    return dict(standard_body_classes=ordinary,edge_orbits=edges//576,
                partitions_per_palette=patterns,palette_batches=distinct,
                minimum_full_batches=max(0,distinct-shortfall),
                max_bodies_per_batch=576,max_rows_per_batch=576*11520,
                ideal_bitset_bytes=576*11520//8,
                ignoring_edges_patterns=centres//576)


if __name__=='__main__':print(json.dumps(census(),indent=2))
