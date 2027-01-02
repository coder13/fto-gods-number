"""Cross-check balanced-color fixes by cycle types of labelled lifts."""
from itertools import permutations
from functools import lru_cache
from global_checker_block_symmetry import (section,preserves,step,solved,
    group_actions,edge,cycles,centralizer,palettes,balanced,require,Counter,product)

@lru_cache(None)
def lifts(col):
    # Lift a color permutation to arbitrary bijections on its four size-3 fibers.
    hist=Counter()
    for perms in product(permutations(range(3)),repeat=4):
        g=[3*col[i]+j for i in range(4) for j in perms[i]]
        hist[cycles(g)]+=1
    return hist

def order(t):
    from math import prod, factorial
    return prod(i**n*factorial(n) for i,n in Counter(t).items())

def audit():
    # Evaluate all 288 paired actions with all 81 edge shifts,
    # without choosing a solved-frame representative per relabelling.
    from global_checker_block_symmetry import play,faces,identity
    right=section()
    trits=[play(identity,[f+8*(a-1) for f,a in zip(faces,d) if a])
           for d in product(range(3),repeat=4)]
    # For each edge action pick the unique corner-fixed positional lift
    # relative to its solved-frame relabelling.
    byEdge={edge(t):t for t in right}
    reps={c:p for p,c in group_actions() if preserves(p) and step(c,step(solved,p))==solved}
    types=Counter()
    fixed=0
    pairs=set()
    for p,c in group_actions():
        if not preserves(p):continue
        inv=bytes(reps[c].index(i) for i in range(60))
        for t in trits:
            q=step(p,t)
            pe=edge(q)
            pairs.add((pe,c))
            if cycles(pe)!=cycles(edge(c)):continue
            y=step(reps[c],byEdge[edge(step(inv,q))])
            mass=centralizer(cycles(pe))
            for sites,labels in palettes():
                ty=cycles([sites.index(y[i]) for i in sites])
                col=tuple(labels.index(c[i]) for i in labels)
                value,rem=divmod(order(ty)*lifts(col)[ty],6**4)
                require(rem==0 and balanced(ty,col)==value,'fixed color count')
                types[ty,col]+=1
                mass*=value
            fixed+=mass
    require(len(pairs)==23328 and fixed==23328*1402469524110848,'total')
    print('distinct actions',len(pairs),'palette cases',len(types),'block classes',fixed//len(pairs))

if __name__=='__main__':audit()
