"""Necessary opening budget before two costed checkerboard runs."""
from collections import Counter
from pathlib import Path
from math import comb
from itertools import product
from global_checker_cells import HIST,TOTAL
from global_checker_route import A,B,factor
from global_checker_fixed13_ceiling import conjugate
from model import moves,identity,play,step,require,rotations,allow

def histogram(faces):
    gens=[m for f in faces for m in (f,f+8)]
    sites=set(range(24,36))|{i for f in faces for i in range(36+3*f,39+3*f)}
    cores,c=factor(gens,set(identity)-sites)
    trits,t=factor(gens,sites)
    require((len(c),len(t))==(11520,81),'factor dimensions')
    require(all(step(cores[c[0][i]],trits[t[0][i]])==moves[m] for i,m in enumerate(gens)),'physical')
    queue=[0]
    dist=bytearray(81*11520)
    dist[0]=1
    for v in queue:
        a,b=divmod(v,81)
        for x,y in zip(c[a],t[b]):
            j=x*81+y
            if not dist[j]:
                dist[j]=dist[v]+1
                queue.append(j)
    require(len(queue)==len(dist) and Counter(dist)==Counter(dict(enumerate(HIST,1))),'histogram')
    for r in rotations:
        require({conjugate(r)[m]%8 for m in faces}==set(faces),'frame')

def block(n):
    if not n:return 1
    return sum(8*12**(k-1)*comb(k-1,n-k) for k in range(1,n+1))

def rules():
    out=set()
    for line in Path(__file__).with_name('results').joinpath('global-checker-coset-labelled-rules.txt').read_text().splitlines():
        x,y=(tuple(int(c,16) for c in w if c!='-') for w in line.split())
        require((len(y),y)<(len(x),x) and play(identity,x)==play(identity,y),'labelled shortlex')
        order=lambda w:(len(w),tuple((m%8,m//8) for m in w))
        out.add(max((x,y),key=order))
    return out

def prefixes(patterns):
    op={a:next(b for b in range(8) if a!=b and step(moves[a],moves[b])==step(moves[b],moves[a])) for a in range(8)}
    for m in range(16):
        require(step(moves[m],moves[m^8])==identity and step(moves[m],moves[m])==moves[m^8],'face')
        for n in range(16):
            opp=op[m%8]==n%8
            require(not opp or ((m%8 in A)!=(n%8 in A) and step(moves[m],moves[n])==step(moves[n],moves[m])),'axis')
            require(bool(allow[m*16+n])==(m%8!=n%8 and not(opp and m%8>n%8)),'grammar')
    partial={(i,) for i in range(16)}
    partial.update(p[:n] for p in patterns for n in range(1,len(p)))
    edges={}
    for state in partial|{()}:
        edges[state]=[]
        for m in range(16):
            if state and not allow[16*state[-1]+m]:continue
            nxt=state+(m,)
            if any(nxt[i:] in patterns for i in range(len(nxt))):continue
            single=not state or op[state[-1]%8]!=m%8
            edges[state].append((next(nxt[i:] for i in range(len(nxt)) if nxt[i:] in partial),single))
    dp={():1}
    result=[[1],[1]]
    for _ in range(12):
        nxt=Counter()
        final=[0,0]
        for state,n in dp.items():
            for dest,single in edges[state]:
                nxt[dest]+=n
                if single:final[int(dest[-1]%8 in A)]+=n
        dp=nxt
        for k in range(2):result[k].append(final[k])
    return result

def check_small(pre,patterns):
    # Enumerate physical actions first, independently select their shortest
    # face-first representative and check every retained singleton ending.
    alphabet=sorted(range(16),key=lambda m:(m%8,m//8))
    seen=set()
    for n in range(5):
        counts=[0,0]
        for w in product(alphabet,repeat=n):
            p=play(identity,w)
            if p in seen:continue
            seen.add(p)
            require(all(w[i:j] not in patterns for i in range(n) for j in range(i+1,n+1)),'physical shortlex lost')
            require(all(allow[16*i+j] for i,j in zip(w,w[1:])),'order conflict')
            if n and (n==1 or step(moves[w[-2]],moves[w[-1]])!=step(moves[w[-1]],moves[w[-2]])):
                counts[int(w[-1]%8 in A)]+=1
        if n:require(all(counts[i]==pre[i][n] for i in (0,1)),'physical shallow census')

def caps(pre):
    return [sum((pre[0][p]+pre[1][p])*u*v for p in range(d+1)
                 for i,u in enumerate(HIST) for j,v in enumerate(HIST) if p+i+j<=23)
            for d in range(13)]

if __name__=='__main__':
    for side in A,B:histogram(side)
    raw=prefixes(set())
    require(raw==[[block(i) for i in range(13)]]*2,'independent normal count')
    patterns=rules()
    refined=prefixes(patterns)
    check_small(refined,patterns)
    print('hist',HIST,'raw',raw[0],'shortlex',refined)
    for p in (raw,refined):
        c=caps(p)
        require(c[11]<TOTAL<c[12],'threshold')
        for d in (3,9,10,11,12):print(d,c[d],c[d]/TOTAL,max(0,TOTAL-c[d]))
