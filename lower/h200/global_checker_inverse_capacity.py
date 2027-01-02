"""Bound the scope of inverse-as-state symmetry on the full legal domain.

Uses the independently audited product description of legal corners, even
edges and two balanced center palettes. Counts are exact for that model.
The bound concerns unique inverses up to the 576 paired actions, not the
usefulness of reversing a particular supplied solving scramble.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import factorial, prod
import json

from inverse_six_test import options
from model import corner_tree, group_actions, require, solved


def parity(p):
    return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2


def cycles(p):
    seen=set()
    out=defaultdict(list)
    for i in range(len(p)):
        if i in seen:continue
        cycle=[]
        while i not in seen:
            seen.add(i);cycle.append(i);i=p[i]
        out[len(cycle)].append(cycle)
    return out


def fixed_even_edges(p,c):
    # Fixed x obeys x o p = inverse(c) o x on the edge labels.
    q=[c.index(i) for i in range(len(p))]
    a,b=cycles(p),cycles(q)
    if {k:len(v) for k,v in a.items()}!={k:len(v) for k,v in b.items()}:
        return 0
    x=[0]*len(p)
    for length,cs in a.items():
        for u,v in zip(cs,b[length]):
            for i,j in zip(u,v):x[i]=j
    z=prod(k**len(v)*factorial(len(v)) for k,v in a.items())
    odd_centralizer=any(k%2==0 or len(v)>1 for k,v in a.items())
    return z//2 if odd_centralizer else (0 if parity(x) else z)


def palette_histogram():
    # Each row is the distribution of a solved colour's three sites.
    rows=[r for r in product(range(4),repeat=4) if sum(r)==3]
    hist=Counter()
    for matrix in product(rows,repeat=4):
        if any(sum(r[j] for r in matrix)!=3 for j in range(4)):continue
        raw=6**4//prod(factorial(v) for r in matrix for v in r)
        # If a cell repeats, its transposition absorbs permutation parity.
        even=raw//2 if all(v<=1 for r in matrix for v in r) else raw
        hist[even]+=raw
    require(sum(hist.values())==369600,'palette mass')
    return hist


def edge_controls():
    from itertools import permutations
    # Exhaustively compare the cycle formula on the four-site permutation
    # group with direct enumeration of even bijections.
    ps=list(permutations(range(4)))
    even=[x for x in ps if not parity(x)]
    for p in ps:
        for c in ps:
            brute=sum(all(x[i]==c[x[p[i]]] for i in range(4)) for x in even)
            require(fixed_even_edges(p,c)==brute,'small edge control')


def main():
    edge_controls()
    hist=palette_histogram()
    both=Counter()
    for a,n in hist.items():
        for b,m in hist.items():both[a*b]+=n*m
    require(sum(both.values())==369600**2,'paired mass')
    # Independent checks of the contingency formula against concrete states.
    from inverse_six_test import PALETTES
    import random
    rng=random.Random(731)
    for _ in range(500):
        x=bytearray(solved)
        for palette in PALETTES:
            sites=[i for i in range(36,60) if solved[i] in palette]
            values=[x[i] for i in sites];rng.shuffle(values)
            for i,v in zip(sites,values):x[i]=v
        from math import factorial,prod
        cells=Counter(zip(solved[36:],x[36:]))
        expected=1
        for palette in PALETTES:
            entries=[v for (a,b),v in cells.items() if b in palette]
            n=6**4//prod(factorial(v) for v in entries)
            expected*=n//2 if max(entries)<=1 else n
        require(options(x)==expected,'inverse option formula')
    acts=list(group_actions())
    require(len(acts)==576 and len({(p[24:36],c[24:36]) for p,c in acts})==576,
            'edge action pairs')
    require(len({p[24:36] for p,c in acts})==48,'edge site actions')
    require(all(len({c[24:36] for q,c in acts if q[24:36]==p[24:36]})==12
                for p,c in acts),'edge colour actions')
    corners=list(corner_tree())
    require(len(corners)==11520,'corner orbit')
    cache={}
    contributions=[]
    for p,c in acts:
        ep=tuple(j-24 for j in p[24:36])
        ec=tuple(j-24 for j in c[24:36])
        edge=fixed_even_edges(ep,ec)
        key=p[:24],c
        if key not in cache:
            cache[key]=sum(bytes(c[x[j]] for j in p[:24])==x for x in corners)
        contributions.append(edge*cache[key])
    domain=239500800*11520
    require(sum(v==domain for v in contributions)==1,'identity fixed count')
    # A set of k distinct inverse colorings in one symmetry orbit needs
    # at least k symmetries fixing their common corner+edge projection.
    # The center assignments and corner+edge projection are independent in
    # the product census. Markov bounds P(stabilizer >= k) by E[stab-1]/(k-1).
    bad_projection=sum(contributions)-domain
    total=369600**2
    small=sum(n for k,n in both.items() if k<=48)
    expected_nonidentity=Fraction(bad_projection,domain)
    bound=Fraction(both[1],total)
    for k,n in both.items():
        if 1<k<=48:
            bound+=Fraction(n,total)*min(Fraction(1),expected_nonidentity/(k-1))
    result=dict(palette_inverse_options=dict(sorted(hist.items())),
        unique_inverse_states=both[1],center_pairs=total,
        options_at_most_48=small,unique_inverse_fraction=str(Fraction(both[1],total)),
        small_options_fraction=str(Fraction(small,total)),
        nonidentity_projection_fixed_sum=bad_projection,projection_domain=domain,
        expected_nonidentity_projection_stabilizers=str(expected_nonidentity),
        potential_unique_mod_symmetry_fraction_upper=str(bound),
        potential_unique_mod_symmetry_percent_upper=float(100*bound),
        scope='Uniform fixed-frame legal coloured states under the product census. '
        'Upper bounds states whose entire inverse set could be one paired-symmetry '
        'orbit. The stabilizer term uses Markov and product independence, not an exact count. '
        'Does not rule out useful inversion of individual supplied scrambles.')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
