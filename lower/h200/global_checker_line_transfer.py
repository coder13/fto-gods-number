"""Universal cap per source and concrete free-site collision test."""
from collections import Counter
from operator import itemgetter
from time import perf_counter
from model import moves,allow,play,undo,group_actions,step,solved
from global_checker_target_shards import body_at,BS
import json,math
t=perf_counter()
E=tuple(range(24,36))
F=E+tuple(BS)
I=tuple(j for j in range(60) if j not in F)
nexts=[tuple(j for j in range(16) if allow[16*i+j]) for i in range(16)]+[tuple(range(16))]
assert __debug__
paths={}
def halves(J):
    act=[itemgetter(*(J.index(p[j]) for j in J)) for p in moves]
    h=Counter()
    def visit(k,i,d,w):
        paths.setdefault(k,[]).append(w)
        h[k]+=1
        if d:
            for j in nexts[i]:visit(bytes(act[j](k)),j,d-1,w+bytes([j]))
    visit(bytes(range(len(J))),16,5,b"")
    return h
H=halves(E)
energy=sum(v*v for v in H.values())
# Full labelled action on the fixed sites. Colored targets can collapse
# labels by at most (3!)^8 in general; use the simpler edge bound instead.
x=solved[:24]+body_at(bytes.fromhex('181a1c191b1f211d201e2322'),873012)
G=[(p,c) for p,c in group_actions() if p[45] in BS]
assert len({step(c,step(x,p))[24:36] for p,c in group_actions()})==576
# Orbit inner product on 12 edge labels. Each meeting admits exactly
# the midpoint stabilizer number of alignments.
from collections import defaultdict
by=defaultdict(list)
for p,c in G:
    by[p[24]-24,c.index(24)].append((itemgetter(*(p[j]-24 for j in E)),c+bytes(196)))
def quotient(edge):
    Q=Counter();idx=defaultdict(list)
    for k,n in H.items():
        e=k.translate(edge+bytes(244))
        a=[bytes(f(e)).translate(c) for j,v in enumerate(e) for f,c in by[j,v]]
        m=min(a)
        Q[m,a.count(m)]+=n
        idx[m].append(k)
    return Q,idx
def dot(a,b):return sum(n*b[k]*k[1] for k,n in a.items())
T,L=quotient(x[24:36])
S,R=quotient(solved[24:36])
cap=math.isqrt(dot(T,T)*288*energy)
assert energy<=dot(T,T)<=288*energy and dot(T,S)<=cap
def candidates(y,z):
    for j,v in enumerate(z[24:36]):
        for p,c in bypos[j]:
            if c[v]==y[24]:yield p,c
bypos=defaultdict(list)
for p,c in G:bypos[p[24]-24].append((p,c))
checks=hits=0
for m in L.keys() & R.keys():
    for k in L[m]:
        for w in paths[k]:
            y=play(x,w)
            for l in R[m]:
                for v in paths[l]:
                    z=play(solved,v)
                    for p,c in candidates(y,z):
                        if all(c[z[p[j]]]==y[j] for j in E):
                            checks+=1
                            hits+=all(c[z[p[j]]]==y[j] for j in BS)
assert checks==dot(T,S)
P=set()
for a in json.load(open('results/global-checker-line-intersection.json'))['probes']:
    for p,c in G:
        P.add(bytes(c[bytes.fromhex(a)[I.index(p[j])]] for j in I))
assert len(P)==360
def shifted(w):
    perm=play(bytes(range(60)),undo(w))
    f=itemgetter(*(I.index(perm[i]) for i in I))
    return {bytes(f(k)) for k in P}
def trial(n):
    labels=set();dist=Counter()
    def visit(w,i):
        if len(w)==n:
            y=play(x,w)
            labels.add(bytes(y[j] for j in F))
            dist[len(P & shifted(w))]+=1
        else:
            for j in nexts[i]:visit(w+[j],j)
    visit([],16)
    return dict(n=n,lines=len(labels),common=sorted(dist.items()))
N=11520*369600
print(json.dumps(dict(half=sum(H.values()),edges=len(H),energy=energy,paired=288*energy,
 target_energy=dot(T,T),target_cap=cap,solved_cap=dot(T,S),solved_line_hits=hits,minimum_explicit_slots=(N+cap-1)//cap,target=x.hex(),
 comparisons=[trial(i) for i in range(3)],seconds=perf_counter()-t),indent=2))
