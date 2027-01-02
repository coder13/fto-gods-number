"""Count B edge groups modulo paired side-preserving actions."""
from collections import Counter
from itertools import product
from math import factorial, prod
from model import group_actions, rotations, parity, moves, play, identity, step, require

def edge(p):
    x=bytes(j-24 for j in p[24:36])
    require(sorted(x)==list(range(12)), 'edge zone')
    return x

def cycles(p):
    seen=set()
    lens=[]
    for x in range(12):
        if x in seen: continue
        a=len(seen)
        while x not in seen:
            seen.add(x)
            x=p[x]
        lens.append(len(seen)-a)
    return tuple(sorted(lens))

def centralizer(t):
    require(len(set(t))<len(t) or any(d%2==0 for d in t),'split conjugacy class')
    return prod(d**n*factorial(n) for d,n in Counter(t).items())//2

faces=(3,4,7,6)
b={moves[m] for f in faces for m in (f,f+8)}
def preserves(p):
    return {step(p,m) for m in b}=={step(m,p) for m in b}

def census():
    trits={edge(play(identity,[f+8*(a-1) for f,a in zip(faces,d) if a]))
           for d in product(range(3),repeat=4)}
    frames=set(map(edge,rotations))
    right={step(t,r) for t in trits for r in frames}
    require(len(right)==972 and not any(map(parity,right)), 'B edge group')
    for g in frames|set(edge(moves[i]) for i in faces):
        require({step(t,g) for t in right}==right, 'closure')
    paired=[(edge(p),edge(c)) for p,c in group_actions() if preserves(p)]
    reps={c:p for p,c in paired}
    require(len(paired)==288 and len(reps)==24,'side preserving order')
    require(all(step(reps[c],r) in {p for p,d in paired if c==d}
                for c in reps for r in frames),'frame cosets')
    out=Counter()
    for c,p in reps.items():
        require(parity(c)==parity(p),'parity')
        require({step(p,t) for t in right}=={step(t,p) for t in right},'normalizer')
        typ=cycles(c)
        mult=sum(cycles(step(p,t))==typ for t in right)
        fixed,rem=divmod(mult*centralizer(typ),len(right))
        require(rem==0,'fixed stripe count')
        out[typ,mult,fixed]+=1
    n,rem=divmod(sum(f*m for (_,_,f),m in out.items()),len(reps))
    require(rem==0,'Burnside')
    return n,out

if __name__=='__main__':
    n,out=census()
    for (t,k,f),m in sorted(out.items()):
        print(m,t,k,f)
    print('orbits',n,'blocks before residual stabilizer',n*369600**2)
