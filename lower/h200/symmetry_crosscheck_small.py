"""Direct fixed-row enumeration and small-subgroup incidence checks.

Each body fixed by an order-three or order-four subgroup contributes once
for each such subgroup in its stabilizer. Subtract the contributions of
the directly enumerated high-order bodies, counting incidences for their
corners too. What remains has body stabilizer exactly three or four.
For full states add back the already counted low-order corner classes
inside the high-order bodies. Recover orders one and two from the
oriented population and the independent Burnside totals of body_census.
"""
from math import factorial
from collections import Counter
from operator import itemgetter
from functools import cache
from itertools import product
from model import group_actions, identity, moves, require, solved, step

A=group_actions()
P=sorted(set(p for p,c in A))
I=P.index(identity)
IDX={p:i for i,p in enumerate(P)}
M=[[IDX[step(p,q)] for q in P] for p in P]
INV=[row.index(I) for row in M]
E=range(24,36)


def site_subgroups(minimum=6):
    todo=[(frozenset([I]),())]
    visited={todo[0][0]}
    for S,gens in todo:
        if len(S)>=minimum: yield S,gens
        for j in range(len(P)):
            if j in S: continue
            G=gens+(j,)
            T={I}
            q=[I]
            for x in q:
                for y in G:
                    z=M[x][y]
                    if z not in T:
                        T.add(z)
                        q.append(z)
            U=frozenset(T)
            if U in visited: continue
            for t in range(len(P)):
                visited.add(frozenset(M[M[t][u]][INV[t]] for u in U))
            todo.append((U,G))


def cycles(p):
    seen=set()
    lengths=[]
    for a in E:
        k=0
        while a not in seen:
            seen.add(a)
            a=p[a]
            k+=1
        if k: lengths.append(k)
    return sorted(lengths)


def lifts(S,gens):
    choices=[[c for p,c in A if p==P[j] and cycles(c)==cycles(p)] for j in gens]
    for colors in product(*choices):
        labels={I:identity}
        q=[I]
        ok=True
        for x in q:
            for y,d in zip(gens,colors):
                z=M[x][y]
                r=step(d,labels[x])
                if z in labels and labels[z]!=r:
                    ok=False
                    break
                if z not in labels:
                    labels[z]=r
                    q.append(z)
            if not ok: break
        if ok:
            require(labels.keys()==S,'generator closure')
            yield list(zip(map(P.__getitem__,gens),colors))


def palettes():
    out={}
    for i in range(24,60):
        todo=[i]
        for j in todo:
            for m in moves:
                if m[j] not in todo: todo.append(m[j])
        require(len(todo)==12,'component size')
        out[i]={solved[j] for j in todo}
    require(len({frozenset(s) for s in out.values()})==3,'component palettes')
    return out


PALETTES=palettes()


def rows(gens,lo,hi):
    # A labelled entry at i forces the entry at p^{-1}(i) to c[label].
    constraints=[(bytes(p.index(j) for j in identity),c) for p,c in gens]
    labels=Counter(solved[lo:hi])
    def search(row,left):
        if len(row)==hi-lo:
            yield bytes(row[i] for i in range(lo,hi))
            return
        i=next(k for k in range(lo,hi) if k not in row)
        for a in PALETTES[i]:
            todo=[(i,a)]
            remain=left.copy()
            new=row.copy()
            for j,b in todo:
                if j in new:
                    if new[j]!=b: break
                    continue
                if not remain[b] or b not in PALETTES[j]: break
                new[j]=b
                remain[b]-=1
                for q,c in constraints:
                    todo.append((q[j],c[b]))
            else:
                yield from search(new,remain)
    yield from search({},labels)


def orbit(b):
    x=solved[:24]+b
    return {bytes(c[x[j]] for j in p[24:]) for p,c in A}


def direct(edge_stabs):
    require(len(P)==48 and len(A)==576,'group order')
    require([c for p,c in A if p==identity and c[24:36]==identity[24:36]]==[identity],
            'nontrivial projection kernel')
    seen=set()
    orders={}
    visited_edges=set()
    types=Counter()
    for S,gens in site_subgroups():
        types[len(S)]+=1
        for G in lifts(S,gens):
            edges=[e for e in rows(G,24,36) if (12-len(cycles(identity[:24]+e)))%2==0]
            for e in edges:
                if e in visited_edges: continue
                x=identity[:24]+e
                images={bytes(c[x[j]] for j in p[24:36]) for p,c in A}
                visited_edges.update(images)
                stab=tuple((p,c) for p,c in A if all(c[x[p[j]]]==x[j] for j in E))
                require(len(images)*len(stab)==576,'edge orbit size')
                edge_stabs[stab]+=1
            if not edges: continue
            for c in rows(G,36,60):
                for e in edges:
                    b=e+c
                    if b in seen: continue
                    images=orbit(b)
                    require(576%(len(images)*len(S))==0,'fixed row')
                    seen.update(images)
                    orders[min(images)]=576//len(images)
    print('site subgroup conjugacy classes',sorted(types.items()),flush=True)
    print('direct body classes',sorted(Counter(orders.values()).items()),flush=True)
    return orders


@cache
def corner_rows():
    # Direct BFS on the corner projection, independent of corner-only words.
    q=[solved[:24]]
    seen=set(q)
    actions=[itemgetter(*m[:24]) for m in moves]
    for x in q:
        for a in actions:
            y=bytes(a(x))
            if y not in seen:
                q.append(y)
                seen.add(y)
    require(len(q)==11520,'corner universe')
    return q


@cache
def fixed_mask(p,c):
    # One byte per corner. At most 48 actions contribute per body.
    perm=itemgetter(*p[:24])
    lookup=c+bytes(196)
    raw=bytes(bytes(perm(x)).translate(lookup)==x for x in corner_rows())
    return int.from_bytes(raw,'little')


def state_classes(b,h):
    x=solved[:24]+b
    stab=[(p,c) for p,c in A if all(c[x[p[j]]]==x[j] for j in range(24,60))]
    require(len(stab)==h,'order mismatch')
    counts=sum(fixed_mask(p,c) for p,c in stab).to_bytes(11520,'little')
    result=Counter()
    for k,n in Counter(counts).items():
        require(k and h%k==0 and n*k%h==0,'nonintegral corner orbit')
        result[k]=n*k//h
    return result,tuple(stab)


@cache
def subgroups():
    result={}
    for S,gens in site_subgroups(3):
        if len(S) not in (3,4): continue
        conjugates={frozenset(M[M[t][u]][INV[t]] for u in S) for t in range(len(P))}
        result[S]=(gens,conjugates)
    return result


def fixed_corners(gens):
    bits=-1
    for p,c in gens: bits &= fixed_mask(p,c)
    return bits.bit_count()


def incidence_totals():
    edge_counts=Counter()
    bodies=Counter()
    states=Counter()
    for S,(gens,conjugates) in subgroups().items():
        for G in lifts(S,gens):
            edges=sum((12-len(cycles(identity[:24]+e)))%2==0 for e in rows(G,24,36))
            if not edges: continue
            edge_counts[len(S)]+=len(conjugates)*edges
            centres=sum(1 for _ in rows(G,36,60))
            count=len(conjugates)*edges*centres
            bodies[len(S)]+=count
            states[len(S)]+=count*fixed_corners(G)
    return edge_counts,bodies,states


@cache
def high_contribution(stab):
    lift={IDX[p]:(p,c) for p,c in stab}
    body=Counter()
    state=Counter()
    for k,(_,conjugates) in subgroups().items():
        for S in conjugates:
            if S<=lift.keys():
                body[len(S)]+=1
                state[len(S)]+=fixed_corners([lift[t] for t in S])
    return body,state


def finish(high_stabs,high_bodies,high_states,edge_stabs):
    edges,bodies,states=incidence_totals()
    high_edges=Counter()
    for stab,n in edge_stabs.items():
        high_edges[len(stab)]+=n
        a,_=high_contribution(stab)
        for k in [3,4]:
            edges[k]-=a[k]*n*(576//len(stab))
    for stab,n in high_stabs.items():
        a,b=high_contribution(stab)
        for k in [3,4]:
            bodies[k]-=a[k]*n*(576//len(stab))
            states[k]-=b[k]*n*(576//len(stab))
    total=factorial(12)//2*(factorial(12)//6**4)**2
    def reconstruct(known,extra,population,classes):
        result=known.copy()
        for k in (3,4):
            require(extra[k]%(576//k)==0,'orbit integrality')
            result[k]+=extra[k]//(576//k)
        # Replace any order-one/two state counts inside high-order bodies.
        result.pop(1,None)
        result.pop(2,None)
        left=population-sum(v*(576//k) for k,v in result.items())
        orbits=classes-sum(result.values())
        require(left%288==0,'low-order divisibility')
        result[1]=left//288-orbits
        result[2]=orbits-result[1]
        return result
    return (reconstruct(high_edges,edges,factorial(12)//2,416888),
            reconstruct(high_bodies,bodies,total,56800010473823856),
            reconstruct(high_states,states,total*11520,654336112126691174304))
