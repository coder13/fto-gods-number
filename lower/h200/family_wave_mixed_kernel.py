"""Compute the labelled move-group order with a deterministic stabilizer chain.

The first 36 base sites are corners and edges. The remaining generators
therefore describe center permutations fixing every corner and edge site.
"""
from math import factorial, prod
from time import monotonic
from model import identity, moves, parity, require
from global_checker_route import A, B

PAD=bytes(196)


def mul(a,b):
    return b.translate(a+PAD)


def inv(p):
    q=bytearray(60)
    for i,j in enumerate(p):q[j]=i
    return bytes(q)


def level(p):
    return next((i for i,j in enumerate(p) if i!=j),60)


def chain(generators,limit=120):
    start=monotonic()
    strong=list(dict.fromkeys(g for g in generators if g!=identity))
    for iteration in range(100):
        require(monotonic()-start<limit,'stabilizer-chain time limit')
        levels=[level(g) for g in strong]
        tables=[]
        for i in range(60):
            active=[g for g,l in zip(strong,levels) if l>=i]
            orbit={i:identity};q=[i]
            for x in q:
                for g in active:
                    y=g[x]
                    if y not in orbit:
                        orbit[y]=mul(g,orbit[x]);q.append(y)
            tables.append({x:(t,inv(t)) for x,t in orbit.items()})
        def sift(h,start):
            for i in range(start,60):
                if h[i]==i:continue
                t=tables[i].get(h[i])
                if t is None:return h,i
                h=mul(t[1],h)
            require(h==identity,'sift')
            return h,60
        extra={}
        for i,table in enumerate(tables):
            active=[g for g,l in zip(strong,levels) if l>=i]
            for x,(tx,_) in table.items():
                for g in active:
                    y=g[x]
                    h=mul(table[y][1],mul(g,tx))
                    if h==identity:continue
                    h,k=sift(h,i+1)
                    if k<60:extra.setdefault((k,h[k]),h)
        if not extra:
            # Independently re-sift every original generator.
            require(all(sift(g,0)[1]==60 for g in generators),'input membership')
            return tables,strong,levels,iteration+1
        strong.extend(extra.values())
    raise ValueError('stabilizer-chain iteration limit')


if __name__=='__main__':
    tables,strong,levels,n=chain(moves)
    sizes=[len(t) for t in tables]
    kernel=[g for g,l in zip(strong,levels) if l>=36]
    palettes=[tuple(i for f in faces for i in range(36+3*f,39+3*f)) for faces in (A,B)]
    require(all(g[i]==i for g in kernel for i in range(36)),'kernel support')
    require(all({g[i] for i in sites}==set(sites) and
                parity([sites.index(g[i]) for i in sites])==0
                for g in kernel for sites in palettes),'kernel parity')
    require(prod(sizes[36:])==(factorial(12)//2)**2,'kernel size')
    require(prod(sizes[:36])==11520*factorial(12)//2,'corner-edge size')
    require(prod(sizes[:36])*369600**2//12==31408133379194880000000,'population')
    print('iterations',n,'strong_generators',len(strong))
    print('orbit_sizes',*sizes)
    print('corner_edge_order',prod(sizes[:36]))
    print('center_kernel_order',prod(sizes[36:]),'kernel_generators',len(kernel))
    print('full_order',prod(sizes))
