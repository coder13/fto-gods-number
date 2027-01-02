"""Integer necessary coverage cuts for a fixed checkerboard sector.

The spectral cut assumes the sector's normalized incidence has second
singular value at most 1/5. No assertion of that hypothesis is made here.
"""
from collections import Counter
from math import isqrt
from random import Random

def ceildiv(a,b):return -((-a)//b)

def endpoints(full,points,m,g):
    """Capacities for owners with a full slice or individual witnesses."""
    owners=set(full)|set(points)
    if len(owners)>m:raise ValueError('owner count')
    freq=Counter()
    for x in owners:
        v=g if x in full else points[x]
        if not 0<=v<=g:raise ValueError('capacity')
        freq[v]+=1
    freq[0]+=m-len(owners)
    out=[(0,0)];n=total=0
    for cap,count in sorted(freq.items()):
        if not count:continue
        n+=count;total+=cap*count;out.append((n,total))
    return out

def joint_lower(g,m,a,b):
    """Ceiling of g*m*(ab - sqrt(a(m-a)b(m-b))/5)/m²."""
    if not (0<=a<=m and 0<=b<=m and m>0):raise ValueError('cut')
    n=g*m
    rad=n*n*a*(m-a)*b*(m-b)
    return max(0,ceildiv(5*n*a*b-isqrt(rad),5*m*m))

def spectral_cut(g,m,afull,apoints,bfull,bpoints,extra=0):
    # For fixed b, -sqrt(a(m-a)) is convex in a, and vice versa.
    # Subtracting a prefix cost is linear between capacity endpoints.
    # Hence a maximum is attained at endpoints in both coordinates.
    aa=endpoints(afull,apoints,m,g)
    bb=endpoints(bfull,bpoints,m,g)
    best=(0,0,0,0,0,0)
    for a,ca in aa:
        for b,cb in bb:
            low=joint_lower(g,m,a,b)
            holes=max(0,low-ca-cb-extra)
            if holes>best[0]:best=(holes,a,b,ca,cb,low)
    return best

def self_test():
    rng=Random(230032)
    for _ in range(2000):
        m=rng.randrange(1,30);g=rng.randrange(1,40)
        x=[rng.randrange(g+1) for _ in range(m)]
        y=[rng.randrange(g+1) for _ in range(m)]
        def encode(z):
            return {i for i,c in enumerate(z) if c==g},{i:c for i,c in enumerate(z) if c<g}
        xf,xp=encode(x);yf,yp=encode(y)
        result=spectral_cut(g,m,xf,xp,yf,yp)[0]
        x.sort();y.sort()
        brute=max(0,max(joint_lower(g,m,a,b)-sum(x[:a])-sum(y[:b])
                        for a in range(m+1) for b in range(m+1)))
        if result!=brute:raise AssertionError((result,brute))
    return 2000

if __name__=='__main__':print('passed',self_test(),'endpoint controls')
