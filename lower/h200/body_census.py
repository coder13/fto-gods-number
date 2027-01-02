"""Exact orbit counts and catalogue coverage. See BODY_CENSUS.md."""
from collections import Counter
from functools import cache
from math import factorial
from operator import itemgetter

from coverage_probe import selected_bodies
from model import (GEN, allow, corner_tree, group_actions, identity, literals,
                   moves, parity, play, require, rotations, solved, step, tables)

E=set(range(24,36))
A={i for i in range(36,60) if solved[i] in (36,37,38,41)}
B=set(range(36,60))-A


def cycles(p,X):
    todo=set(X); res=[]
    while todo:
        i=min(todo); a=[]
        while i in todo:
            todo.remove(i); a.append(i); i=p[i]
        assert i==a[0]
        res.append(a)
    return sorted(res,key=len)


def check_reachability():
    for X,w in [(E,[0,3,8,11]*5),(A,[0,3,13]*280),(B,[0,1,12]*28)]:
        assert len(X)==12
        for m in moves:
            assert set(m[i] for i in X)==X and not parity([m[i] for i in sorted(X)])
        g=play(identity,w)
        support=frozenset(i for i in range(24,60) if g[i]!=i)
        assert support<=X and len(support)==3
        seen={support};queue=[support]
        for s in queue:
            for m in moves:
                t=frozenset(m[i] for i in s)
                if t not in seen:
                    seen.add(t);queue.append(t)
        assert len(seen)==220
        print('all triples',support,len(seen))
    # Corner-only returns realize 11520; closure under all turns gives matching upper.
    corners=corner_tree()
    for p in moves:
        assert all(step(x,p[:24]) in corners for x in corners)
    gens = literals(GEN)
    for p,c in zip(gens[:6],gens[6:12]):
        assert all(step(c,step(x,p[:24])) in corners for x in corners)
    return corners


def fixed_edges(p,c):
    a,b=cycles(p,E),cycles(c,E)
    if list(map(len,a))!=list(map(len,b)): return 0
    # Every occurring cycle type admits an odd centralizer element.
    h=Counter(map(len,a))
    assert any(k%2==0 or v>=2 for k,v in h.items())
    n=1
    for k,v in h.items(): n*=k**v*factorial(v)
    return n//2


@cache
def fill(lengths,color,allowed):
    # Used multiplicities are encoded as 8-tuples.
    dp={(0,)*8:1}
    for k,palette in zip(lengths,allowed):
        q=Counter()
        for init in palette:
            j=init; cnt=[0]*8
            for _ in range(k):
                cnt[j]+=1;j=color[j]
            if j!=init:continue
            for s,v in dp.items():
                t=tuple(a+b for a,b in zip(s,cnt))
                if max(t)<=3:q[t]+=v
        dp=q
    return dp.get((3,)*8,0)


def fixed_centres(p,c):
    a=cycles(p,A|B)
    palettes={i:tuple(sorted({solved[j]-36 for j in X})) for X in [A,B] for i in X}
    color=tuple(i-36 for i in c[36:44])
    assert sorted(color)==list(range(8))
    assert all(tuple(sorted(color[j] for j in palettes[p[i]]))==palettes[i] for i in A|B)
    inverse=tuple(color.index(j) for j in range(8))
    return fill(tuple(map(len,a)),inverse,tuple(palettes[x[0]] for x in a))


def census():
    require(__debug__, 'run with assertions enabled')
    corners=check_reachability()
    assert solved[24:36]==identity[24:36]
    assert Counter(solved[36:])==Counter({i:3 for i in range(36,44)})
    ne=0
    tables()
    hist=Counter(); nb=ns=0
    for p,c in group_actions():
        e=fixed_edges(p,c); z=fixed_centres(p,c)
        ne+=e
        k=0
        if e*z:
            f=itemgetter(*p[:24])
            k=sum(bytes(f(x)).translate(c.ljust(256,b'\0'))==x for x in corners)
        hist[e,z,k]+=1;nb+=e*z;ns+=e*z*k
    assert nb%576==ns%576==0
    print(hist)
    assert ne==576*416_888
    print("edge classes",ne//576)
    print('body classes',nb//576,'state classes',ns//576)
    # 12 pure site rotations act freely on bodies by edge permutation.
    assert set((r,identity) for r in rotations)<=set(group_actions())
    assert len({r[24:36] for r in rotations})==12
    assert all(step(p,q) in rotations for p in rotations for q in rotations)
    assert nb//576==56_800_010_473_823_856
    assert ns//576==654_336_112_126_691_174_304
    total=factorial(12)//2*(factorial(12)//6**4)**2*len(corners)//12
    assert total==31_408_133_379_194_880_000_000
    n,bodies=selected_bodies()
    o=Counter()
    for b in bodies:
        s=solved[:24]+b
        assert set(s[24:36])==E and not parity(s[24:36])
        for sites in A,B:
            assert Counter(s[i] for i in sites)==Counter(solved[i] for i in sites)
        orbit={step(c,step(s,p[24:])) for p,c in group_actions()}
        o[min(orbit)]=len(orbit)
    print('catalogue IDs, orbits, bodies, positions',n,len(o),sum(o.values()),960*sum(o.values()))
    assert len(o)==n==1438 and sum(o.values())==100452
    print('radius, normal words through radius, upper bound on fraction')
    last=[1]*16
    volume=1
    for radius in range(13):
        if radius:
            volume+=sum(last)
            last=[sum(last[a]*allow[16*a+b] for a in range(16)) for b in range(16)]
        print(radius,volume,960*sum(o.values())*volume/total)
    assert volume==29_393_241_312_033
    assert 960*sum(o.values())*volume*10000<903*total


if __name__=='__main__':
    census()
