"""Burnside count on the solved-corner slice, preserving B as the finish."""
from collections import Counter
from functools import lru_cache
from global_checker_stripe_symmetry import (census,edge,faces,preserves,cycles,
    centralizer,group_actions,rotations,play,step,identity,require,product)
from model import solved

def corner(g): return step(solved,g)[:24]

def section():
    # Commute B generators to keep the edge row unchanged.
    gen=[play(identity,[a,b,a+8,b+8]) for a in faces for b in faces if a!=b]
    q=[identity]
    bank={corner(identity):identity}
    for p in q:
        for g in gen:
            t=step(p,g)
            old=bank.setdefault(corner(t),t)
            if old is t:q.append(t)
            else:require(old==t,'corner ambiguity')
    require(len(bank)==11520 and all(edge(t)==edge(identity) for t in q),'corner bank')
    inverse={corner(bytes(t.index(i) for i in range(60))):t for t in q}
    def fix(p):
        t=step(p,inverse[corner(p)])
        require(corner(t)==solved[:24] and edge(t)==edge(p),'corner correction')
        return t
    # Frames may be applied before the B corrections by conjugation.
    out=[fix(play(r,[f+8*(a-1) for f,a in zip(faces,d) if a]))
         for r in rotations for d in product(range(3),repeat=4)]
    require(len(set(map(edge,out)))==972,'unique edge actions')
    require(all(x[:24]==identity[:24] for x in out),'pointwise corner fixation')
    # Check the generated subgroup with full 60-site actions.
    group=set(out)
    generated={identity}
    generators=[]
    for g in out:
        if g in generated:continue
        generators.append(g)
        queue=list(generated)
        for x in queue:
            for h in generators:
                y=step(x,h)
                require(y in group,'closure')
                if y not in generated:
                    queue.append(y)
                    generated.add(y)
    require(group==generated,'section generators')
    return out

@lru_cache(None)
def balanced(lens,c):
    ways={(0,0,0,0):1}
    for length in lens:
        nxt=Counter()
        for a in range(4):
            inc=[0]*4
            b=a
            for _ in range(length):
                inc[b]+=1
                b=c[b]
            if b!=a:continue
            for counts,n in ways.items():
                z=tuple(x+y for x,y in zip(counts,inc))
                if max(z)<=3:nxt[z]+=n
        ways=nxt
    return ways.get((3,3,3,3),0)

def palettes():
    for labels in [(36,37,38,41),(39,40,42,43)]:
        sites=[i for i in range(36,60) if solved[i] in labels]
        yield sites,labels

def fixed(p,c):
    count=1
    for sites,labels in palettes():
        perm=bytes(sites.index(p[i]) for i in sites)
        col=tuple(labels.index(c[i]) for i in labels)
        count*=balanced(cycles(perm),col)
    return count

def run():
    right=section()
    reps=[(p,c) for p,c in group_actions() if preserves(p) and step(c,step(solved,p))==solved]
    require(len(reps)==24,'relabel count')
    group=set(reps)
    for p,c in reps:
        require({step(p,t) for t in right}=={step(t,p) for t in right},'full normalizer')
        require(all((step(p,u),step(v,c)) in group for u,v in reps),'paired closure')
    require(len(set((step(p,t),c) for p,c in reps for t in right))==24*972,'group size')
    rows=Counter()
    for p,c in reps:
        ty=cycles(edge(c))
        valid=[step(p,t) for t in right if cycles(edge(step(p,t)))==ty]
        mass=sum(fixed(v,c) for v in valid)*centralizer(ty)
        m,r=divmod(mass,972)
        require(r==0,'nonintegral fixed set')
        rows[ty,len(valid),m]+=1
    for (ty,num,m),n in sorted(rows.items()):print(n,ty,num,m)
    count,r=divmod(sum(n*m for (_,_,m),n in rows.items()),24)
    require(r==0 and rows[(cycles(edge(identity)),1,33659265024000000)]==1,'population')
    print('block orbits',count,'extra reduction',census()[0]*369600**2-count)

if __name__=='__main__':run()
