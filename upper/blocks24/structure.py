"""A proper overgroup of the four alternate faces, with a coordinate for its body orbits."""
from collections import Counter
from itertools import combinations
from math import factorial, prod
from scan import A, B, OPP, ORDER, ROOT, identity, moves, play, project, require, solved, step
from model import parity, rotations
import sys
sys.path.insert(0,str(ROOT/'upper'))
from convert import move
from stickers32 import moves as named

MACRO='34b53cb'
PAIR=(1,3)
I=bytes(range(12))
NAMES={move(s):s for s in named()}


def inv(x):
    return bytes(x.index(i) for i in range(len(x)))


def conj(x,y):
    return step(step(x,y),inv(x))


def blocks(p):
    q=project(p)
    e,a,b=(bytes(x-i for x in q[i:i+12]) for i in (0,12,24))
    return p[:24],e,a,b


def generated(gens):
    """Finite permutation closure, enumerating only the small factors."""
    one=bytes(range(len(gens[0])))
    queue=[one]
    seen={one}
    for g in queue:
        for h in gens:
            k=step(g,h)
            if k not in seen:
                seen.add(k)
                queue.append(k)
    return seen


def inV(b):
    return (not parity(b) and all(b[i+1]==(b[i]^1) for i in range(0,12,2))
            and not parity([j//2 for j in b[::2]]))


def check_H():
    # Each B action identifies its corner permutation. Tree differences
    # with the same B action are pure trits, and generate all 81 choices.
    gens=[blocks(moves[i]) for i in A]
    for c,e,a,b in gens:
        require(e==a and inV(b),'generator coupling')
    tree={I:(identity[:24],I)}
    queue=[I]
    diffs=set()
    for y in queue:
        u,x=tree[y]
        for c,e,a,b in gens:
            z=step(y,b)
            corner,trit=step(u,c),step(x,e)
            if z not in tree:
                tree[z]=corner,trit
                queue.append(z)
            else:
                ref,t=tree[z]
                require(corner==ref,'H coupling')
                diffs.add(step(trit,inv(t)))
    require(len(tree)==len({c for c,t in tree.values()})==11520,'graph size')
    require(len(generated(list(diffs)))==81,'independent trits')
    require(all(inV(b) for b in tree),'pair action')
    # The four A turns generate the entire physical corner group.
    corners={c for c,t in tree.values()}
    require(all(p[:24] in corners for p in moves),'missing corner action')
    return tree


def prove(tree,word):
    c,e,a,b=blocks(play(identity,word))
    require(b in tree,'bad B action')
    require(all(e[j]==j-j%3+(e[j-j%3]+j%3)%3 and e[j]//3==j//3
                for j in range(12)),'not a trit')
    # Cancel the element of H with exactly the same B and E actions.
    residual=step(c,inv(tree[b][0]))
    m=step(a,inv(e))
    pair=tuple(sorted({j//3 for j in range(12) if m[j]!=j}))
    require(len(pair)==2 and not parity(m),'six-site support')
    # Commutators against the graph of C at zero trit give pure corners.
    cc=[moves[i][:24] for i in A]
    pure=[step(conj(residual,d),inv(d)) for d in cc]
    for depth in range(4):
        if len(generated(pure))==11520:break
        pure=list(set(pure+[conj(d,u) for d in cc for u in pure]))
    else:raise ValueError('corner group incomplete')
    # With corners removed, conjugate by the two triple rotations.
    trits=[blocks(moves[A[i]])[1] for i in pair]
    aa=[conj(x,m) for x in generated(trits)]
    require(len(generated(aa))==360,'missing alternating group')
    return pair


def vkey(row):
    """Exact colour invariant for the 6 pairs, even pair permutation and even flips."""
    edges=[tuple(sorted((a,b))) for a,b in zip(row[::2],row[1::2])]
    p=0 if len(set(edges))<6 else parity(edges)
    f=0 if any(a==b for a,b in edges) else sum(a>b for a,b in zip(row[::2],row[1::2]))%2
    return tuple(sorted(edges)),p,f


def quotient(edge,a,b,pair=PAIR,joint=False):
    # Left-to-right body arrays in ORDER, with distinct edge labels.
    # Align the smallest label in each edge triple and transport the
    # unmerged A triples by the very same rotation.
    out=[]
    for j in range(4):
        if joint and j in pair:continue
        k=3*j
        trip=edge[k:k+3]
        i=trip.index(min(trip))
        out.extend(trip[i:]+trip[:i])
        if j not in pair:out.extend(a[k+i:k+3]+a[k:k+i])
    # The six remaining A colours are forced by the other six.
    return tuple(out),vkey(b)


def joint_check(tree):
    # The B/corner action of this word is already on the old graph.
    # After removing it at zero trit, the two remaining six-site actions
    # and the two diagonal trits generate the full A6 x A6.
    word=[int(z,16) for z in '3021a8b']
    y=play(identity,word)
    c,e,a,b=blocks(y)
    require(b in tree and c==tree[b][0],'joint graph')
    gens=[]
    for w in [moves[A[0]],moves[A[1]],y]:
        c,e,a,b=blocks(w)
        require(e[6:]==a[6:]==I[6:] and not parity(e) and not parity(a),'joint support')
        gens.append(e[:6]+bytes(j+6 for j in a[:6]))
    require(len(generated(gens))==360**2,'joint action')
    print('joint',' '.join(NAMES[i] for i in word),'with H',933120*14400,
          'with K',933120*14400*11520)
    return y


def rows():
    for x in combinations(range(12),3):
        left=set(range(12))-set(x)
        for y in combinations(sorted(left),3):
            rest=left-set(y)
            for z in combinations(sorted(rest),3):
                row=bytearray([3]*12)
                for i,g in enumerate([x,y,z]):
                    for j in g:row[j]=i
                yield bytes(row)


def orbit_sizes():
    # Independent flood fills check all visible B keys. A6 acts on the
    # selected multiset as S6 since some colour occurs twice.
    seen=set()
    keys=set()
    sizes=Counter()
    asizes=Counter()
    generators=[blocks(moves[i])[3] for i in A]
    for r in rows():
        n=720//prod(factorial(x) for x in Counter(r[:6]).values())
        asizes[n]+=1
        if r in seen:continue
        key=vkey(r)
        require(key not in keys,'orbit collision')
        keys.add(key)
        seen.add(r)
        queue=[r]
        for x in queue:
            require(vkey(x)==key,'orbit split')
            for p in generators:
                y=step(x,p)
                if y not in seen:
                    seen.add(y)
                    queue.append(y)
        sizes[len(queue)]+=1
    require(len(seen)==sum(asizes.values())==369600,'centre space')
    return asizes,sizes


def main():
    tree=check_H()
    joint_check(tree)
    def sig(s):
        x,y,z=(bytes(s[t] for t in ORDER[i:i+12]) for i in range(0,36,12))
        return quotient(x,y,z,(0,1),True)
    require(sig(solved)==sig(play(solved,[0])) and
            sig(play(solved,[3]))!=sig(play(solved,[0,3])),'right orbit counterexample')
    _,e0,a0,b0=blocks(play(identity,[int(z,16) for z in '3028b']))
    require(e0==a0==blocks(moves[2])[1] and
            any(b0[j+1]!=(b0[j]^1) for j in range(0,12,2)),'free B extension')
    w=[int(x,16) for x in MACRO]
    require(w[3] in A and w[:3]==[x^8 for x in reversed(w[4:])],'conjugate')
    require(prove(tree,w)==PAIR,'pair')
    # Every pair has one such length-seven extension.
    words={}
    for x in B:
        for y in B:
            if y==x:continue
            u=[x,y,x^8,OPP[y],x,y^8,x^8]
            key=prove(tree,u)
            words.setdefault(key,''.join(format(i,'x') for i in u))
    require(len(words)==6,'pair coverage')
    print('native',MACRO,'physical',' '.join(NAMES[i] for i in w))
    print('all six',sorted(words.items()))
    print('H',11520*81,'K',11520**2*81,'L',11520**2*81*360)
    print('B solved orbit',len({step(bytes(solved[x] for x in ORDER[24:]),p) for p in tree}))
    asizes,bsizes=orbit_sizes()
    print('A orbits by size',sorted((n,c//n) for n,c in asizes.items()))
    print('B orbits by size',sorted(bsizes.items()))
    print('body sizes',81*min(asizes)*min(bsizes),81*max(asizes)*max(bsizes))
    n=(239500800//81)*sum(c//n for n,c in asizes.items())*sum(bsizes.values())
    print('body blocks before rotations L and Q',n,n//40)
    require(81*(239500800//81)*sum(asizes.values())*sum(k*v for k,v in bsizes.items())
            ==239500800*369600**2,'body mass')

if __name__=='__main__':main()
