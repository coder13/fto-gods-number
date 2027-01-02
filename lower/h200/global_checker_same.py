"""Same-class ends. Count the support matrix independently by fixed points."""
from collections import Counter
from functools import lru_cache
from math import factorial,prod
import json

from global_checker_route import A, B_SITES, factor
from model import require, parity


def cycles(p):
    left = set(range(len(p)))
    out = []
    while left:
        i = next(iter(left))
        n = 0
        while i in left:
            left.remove(i)
            i = p[i]
            n += 1
        out.append(n)
    return tuple(sorted(out))


def commuting(shape):
    # A single even-length cycle or a swap of two equal odd cycles
    # is an odd centralizer element. Otherwise every element is even.
    n = prod(k**v*factorial(v) for k,v in Counter(shape).items())
    return n if all(k%2 for k in shape) and len(shape)==len(set(shape)) else n//2


@lru_cache(None)
def fixed(shape,relabel,stock=(3,3,3,3)):
    if not shape:
        return int(not any(stock))
    n = 0
    for x in range(4):
        y = x
        remaining = list(stock)
        for _ in range(shape[0]):
            remaining[y]-=1
            y = relabel[y]
        if y==x and min(remaining)>=0:
            n+=fixed(shape[1:],relabel,tuple(remaining))
    return n


def size():
    cores,_ = factor(A,set(range(24))|set(B_SITES))
    perms = {tuple(B_SITES.index(q[i]) for i in B_SITES) for q in cores}
    require(len(cores)==len(perms)==11520 and not any(map(parity,perms)),'core action')
    disp = Counter()
    labels = Counter()
    for p in perms:
        c = cycles(p)
        disp[c]+=1
        r = tuple(p[3*i]//3 for i in range(4))
        if all(p[j]//3==r[j//3] for j in range(12)):
            require(not parity(r),'odd relabelling')
            labels[c,cycles(r),fixed(c,r)]+=1
    require(sum(labels.values())==12,'renamings')
    rows,i = divmod(sum(v*commuting(c) for c,v in disp.items()),len(cores))
    cols,j = divmod(sum(k[-1]*v for k,v in labels.items()),12)
    require(i==j==0,'nonintegral orbit count')
    return dict(displacements=[dict(cycles=c,count=n,fixed=commuting(c))
                               for c,n in sorted(disp.items())],
                labels=[dict(cycles=c,colours=r,count=v,fixed=k)
                        for (c,r,k),v in sorted(labels.items())],
                classes=rows,columns=cols,bytes=rows*((cols+63)//64)*8)


if __name__=='__main__':
    print(json.dumps(size(),indent=2))
