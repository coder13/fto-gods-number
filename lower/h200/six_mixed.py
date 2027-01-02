"""Check center-lift transport on solved words. No new solution claims.

Run python3 -B lower/h200/six_mixed.py. Each retained representative x
needs one explicit site permutation V satisfying x = solved V. Given a
turn m followed by (p,c), choose R with c solved p = solved R. Then
A = R p^-1 satisfies solved A = c solved, so V' = A V m p is a valid
new lift. Include any final stabilizer action in (p,c). For three links
compose A = A3 A2 A1 and B = m1 p1 m2 p2 m3 p3. A target T has actual
center labels (T A V B)[36:60]. This requires neither monochromatic
triples nor branching over label assignments.

One way to use it is to retain lifts through shell eight and stream
three more moves on that side. Preserve the predecessor that gave V
for replay. Arbitrary repeated-center shuffles can pass a necessary
matrix check while representing an entirely different start. Discarding
alternate lifts makes the approach positive-only. This script follows
known words through canonicalization, varying the target within its
orbit, and does not assert a sampled solver finds any particular hit.
"""
from collections import Counter
from functools import cache
from math import factorial,prod
from model import (frames,group_actions,identity,moves,play,require,
                   rotations,solved,step,undo)
from inverse_six_test import conjugate
from twist_ball import edge
from symmetric import orbit
from order_six import targets,audit,fmt
from order_six_followup import combined

def inv(x):
    return bytes(x.index(i) for i in identity)

@cache
def action(p,c):
    r=rotations[frames.index(step(c,step(solved,p)))]
    a=step(r,inv(p))
    require(step(c,solved)==step(solved,a),'incorrect left action')
    return a

def canonical(x):
    _,ties=edge(x[24:36])
    return min((step(x,p).translate(c),p,c[:60]) for p,c in ties)

def matrix(x,y):
    return Counter(zip(x[36:],y[36:]))

def opportunities(t):
    # Count possible target center images for fixed colored x=S V.
    # Allow all even V permuting sites within the two 12-site palettes.
    cells=matrix(solved,t)
    n=[]
    for part in (orbit(36),orbit(45)):
        labels={solved[j] for j in part}
        v=6**4//prod(factorial(m) for (c,_),m in cells.items() if c in labels)
        n.append(v//2 if v==6**4 else v)
    return prod(n)

def trial(t,w):
    # Follow a known prefix while independently canonicalizing each step.
    # Renaming future moves preserves the actual word on the target.
    x,v=solved,identity
    t0=t
    ren=list(range(16))
    ptotal=identity
    first=[]
    split=min(11,len(w))
    for m in w[:split]:
        turn=ren[m]
        x,p,c=canonical(step(x,moves[turn]))
        a=action(p,c)
        # A move followed by the canonical action x -> c x p.
        v=step(a,step(v,step(moves[turn],p)))
        t=step(c,step(t,inv(a)))
        first=[conjugate(p)[i] for i in first+[turn]]
        ren=[conjugate(p)[j] for j in ren]
        ptotal=step(ptotal,p)
        require(step(solved,v)==x,'lost center lift')
    y=step(t,v)
    require(matrix(x,y)==matrix(solved,t),'wrong center table')
    last=[ren[m] for m in w[split:]]
    require(play(y,last) in frames,'right path')
    r=play(v,undo(first))
    require(r in rotations and play(r,first)==v,'frame recovery')
    # Independently replay an answer on the represented target. No
    # assumption that the target has monochromatic triples is used.
    renamed=[conjugate(inv(r))[m] for m in first+last]
    require(play(t,renamed) in frames,'translated replay')
    p=step(ptotal,inv(r))
    word=[conjugate(inv(p))[m] for m in renamed]
    require(play(t0,word) in frames and word==list(w),'original replay')
    return word

def main():
    for p,c in group_actions():action(p,c)
    q=targets()
    counts=Counter(map(opportunities,q))
    print('forward center multiplicity',sorted(counts.items()),flush=True)
    done=combined(q)
    tests=[]
    for i,w in done.items():
        v=trial(q[i],w)
        tests.append(f'{i}\t{q[i].hex()}\t{fmt(v)}')
    require(audit(q,tests)==done,'dual replay')
    print('dual replay',len(done),'mixed',sum(opportunities(q[i])>1 for i in done))
    print('mixed lengths',sorted(Counter(len(w) for i,w in done.items() if opportunities(q[i])>1).items()))

if __name__=='__main__':main()
