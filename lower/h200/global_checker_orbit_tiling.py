"""Unlimited B then A on one physical edge. Common final A trit, abstract seed capacity by palette pair."""
from collections import Counter
from itertools import combinations
from operator import itemgetter
from math import lcm
from time import perf_counter
from global_checker_route import A,B,B_SITES,factor
from model import identity,solved,moves,step
from functools import lru_cache

def colorings():
    slots=set(range(12))
    for a in combinations(slots,3):
        r=slots-set(a)
        for b in combinations(r,3):
            s=r-set(b)
            for c in combinations(s,3):
                x=bytearray(12)
                for i in a:x[i]=1
                for i in b:x[i]=2
                for i in c:x[i]=3
                yield bytes(x)

def inv(x):return bytes(x.index(i) for i in range(len(x)))
@lru_cache(None)
def table(x):return x+bytes(256-len(x))
def mul(x,y):return y.translate(table(x))
def core(faces):
    support=set(range(24,36))|{36+3*f+j for f in faces for j in range(3)}
    group,_=factor(faces,set(identity)-support)
    assert len(group)==len({step(solved,x)[:24] for x in group})==11520
    return group

def stabilizers(G,sites):
    remaining=set(colorings())
    assert len(remaining)==369600
    gets=[itemgetter(*(sites.index(p[i]) for i in sites)) for p in G]
    sizes=Counter()
    # Iterate a frozen order, avoiding repeated scans of the shrinking set.
    for x in sorted(remaining):
        if x not in remaining:continue
        stab=[]
        old=len(remaining)
        for g,get in zip(G,gets):
            y=bytes(get(x))
            remaining.discard(y)
            if y==x:stab.append(g[:24])
        assert (old-len(remaining))*len(stab)==len(G)
        sizes[frozenset(stab)]+=1
    assert not remaining
    return sizes

def audit():
    start=perf_counter()
    U,V=core(B),core(A)
    G=[x[:24] for x in U]
    N=len(G)
    assert set(G)=={x[:24] for x in V}
    gens=[moves[i][:24] for i in B]
    def orbit(H):
        queue=[H];seen={H}
        for L in queue:
            for g in gens:
                M=frozenset(mul(mul(g,h),inv_g[g]) for h in L)
                if M not in seen:queue.append(M);seen.add(M)
        assert N%len(queue)==0
        return queue
    inv_g={g:inv(g) for g in gens}
    AS=tuple(i for i in range(36,60) if i not in B_SITES)
    cache={};classes=[]
    def compress(data):
        counts=Counter()
        for H,f in data.items():
            if H not in cache:
                orb=orbit(H)
                for K in orb:cache[K]=len(classes)
                classes.append(orb)
            counts[cache[H]]+=f
        return counts
    left=compress(stabilizers(U,AS));right=compress(stabilizers(V,B_SITES))
    print('classes',[(i,len(c[0]),len(c),left[i],right[i]) for i,c in enumerate(classes)])
    assert all(all(p[i]//4==p[i//4*4]//4 for i in range(24)) for p in G)
    V0={p for p in G if all(p[i]//4==i//4 for i in range(0,24,4))}
    assert len(V0)==32
    print('kernel intersections',[len(V0&c[0]) for c in classes])
    # Representatives X with XH=G, XH containing the kernel, or
    # XH surjecting onto the quotient, respectively.
    def pi(x):return tuple(x[i]//4 for i in range(0,24,4))
    quotient=set(map(pi,G))
    assert len(quotient)==360
    @lru_cache(None)
    def reps(H,mode):
        keys=set();result=[]
        project=pi if mode=="quot" else lambda x:x
        domain=sorted(V0) if mode=="ker" else G
        for x in domain:
            if project(x) in keys:continue
            result.append(x)
            keys.update(project(mul(x,h)) for h in H)
        assert keys.issuperset(map(project,domain))
        return result
    def check(H,K,i,j,expected):
        cases=[('all','one'),('one','all'),('quot','ker'),('ker','quot')]
        def options(L,mode):return reps(L,mode) if mode!='one' else G[:1]
        xmode,tmode=min(cases,key=lambda pair:len(options(H,pair[0]))*len(options(K,pair[1])))
        X=options(H,xmode);T=options(K,tmode)
        assert len(X)*len(T)==expected
        # Explicit nonidentity centre target and its entire corner fibre.
        u=G[(173*i+53*j+11)%N]
        products=[mul(mul(mul(x,h),u),r) for x in X for h in H for r in T]
        reached={mul(z,k) for z in products for k in K}
        assert reached==all_g
        # Independently count H c and c K intersections for every c.
        # Compact representatives use minimal encoded coset labels.
        return len(set(zip((partition_cached(H,False)[g] for g in G),
                           (partition_cached(K,True)[g] for g in G))))
    @lru_cache(None)
    def partition_cached(L,reverse):
        labels={}
        for x in G:
            if x in labels:continue
            for h in L:labels[mul(x,h) if reverse else mul(h,x)]=x
        return labels
    all_g=set(G)
    sufficient=0
    total=bound=constructible=tiles=loss=0
    for i,f in left.items():
        H=classes[i][0]
        for j,t in right.items():
            orb=classes[j];K=orb[0]
            den=lcm(len(H),len(K))
            weighted=sum(den//len(H&L) for L in orb)*(N//len(orb))
            assert weighted%den==0
            distinct=weighted//den
            volume=(N//len(H))*(N//len(K))*N
            need=(volume+distinct*N-1)//(distinct*N)
            total+=f*t*volume;bound+=f*t*need
            h0,k0=len(H&V0),len(K&V0)
            cost=min(N//len(H),N//len(K),N//((len(H)//h0)*k0),N//((len(K)//k0)*h0))
            assert cost>=need and check(H,K,i,j,cost)==distinct
            sufficient+=f*t*cost
            if cost*N*N==volume:
                assert distinct==N and need*N*N==volume
                constructible+=f*t*volume;tiles+=f*t*need
            elif distinct==N: print("unresolved",i,j)
            if distinct<N:loss+=f*t*volume
    assert total==369600**2*N
    assert (bound,sufficient,tiles)==(12004268,13835520,10154880)
    print('sufficient',sufficient,'volume',total,'minimum',bound,'increase',bound-total//N**2,
          'tileable',constructible,constructible/total,'seeds',tiles,
          'forced overlap',loss/total,'seconds',perf_counter()-start)

if __name__=='__main__': audit()

def cost_limit(balls):
    # The two projected checkerboards are conjugate, so maximizing
    # over every pair of trits is independent of the trit numbering.
    levels=[[sum((mask>>t)&1 for mask in row) for row in balls] for t in range(81)]
    assert all(row[-1]==11520 for row in levels)
    pop=369600**2*11520
    for k in range(8,23):
        cap=max(sum((x[d]-(x[d-1] if d else 0))*y[min(11,k-d)]
                    for d in range(min(k,11)+1)) for x in levels for y in levels)
        print('tail budget',k,'maximum',cap,'necessary',(pop+cap-1)//cap,
              'common final trit',max(12004268,(pop+cap-1)//cap))
