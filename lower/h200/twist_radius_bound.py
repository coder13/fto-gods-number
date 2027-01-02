"""Offline upper bound on the number of twist-ball keys through radius 11.

Take the least (length, then face, then direction) word from solved for
each full symmetry orbit. Every prefix must also be the least word of
its orbit. Otherwise replace the prefix and transport the suffix by
the matching symmetry. This works even when a frame changes. A prefix
also cannot contain a shorter or earlier equivalent site permutation.
Enumerate actual full-state keys through a small radius, then count all
continuations avoiding the checked forbidden substrings. The latter
is an upper bound since different continuations may still merge.
"""
from collections import Counter,defaultdict
from functools import cache
from operator import itemgetter
from model import allow,group_actions,moves,require,solved,play,identity,tables,frames
from short_relations_driver import discover,shortlex

ORDER=tuple(j for i in range(8) for j in (i,i+8))
MOVE=[itemgetter(*m) for m in moves]
BY_SITE={}
for p,c in group_actions():
    BY_SITE.setdefault(p,{})[c.index(24)]=c+bytes(196)
require(len(BY_SITE)==48 and all(len(t)==12 for t in BY_SITE.values()),'action split')
ACTIONS=[(p[24],itemgetter(*p[24:36]),itemgetter(*p),c) for p,c in BY_SITE.items()]


def key(x):
    # Each of 48 site maps has exactly one colour action putting 24 first.
    best=b'\xff'
    for k,get,full,t in ACTIONS:
        c=t[x[k]]
        e=bytes(get(x)).translate(c)
        if e>best: continue
        v=bytes(full(x)).translate(c)
        if e<best or v<rep: best,rep=e,v
    return rep


def critical(rules):
    # Overlap two known left sides on a length-seven word. Reduce the
    # two alternatives separately. Different irreducible results yield
    # a new oriented equality, checked again on the full permutation.
    replace=dict(rules)
    for a in ORDER:
        for b in ORDER:
            if allow[16*a+b]: continue
            replace[bytes([a,b])]=bytes([a^8]) if a==b else (b'' if a==b^8 else bytes([b,a]))

    def reduce_word(w):
        for n in (2,5,6):
            for i in range(len(w)-n+1):
                v=replace.get(w[i:i+n])
                if v is not None: return reduce_word(w[:i]+v+w[i+n:])
        return w

    starts=defaultdict(list)
    for w,v in replace.items():
        for i in range(1,len(w)): starts[w[:i],len(w)].append((w,v))
    more={}
    for w,v in replace.items():
        for i in range(1,len(w)):
            for a,b in starts.get((w[-i:],7-len(w)+i),()):
                x=reduce_word(v+a[i:])
                y=reduce_word(w[:-i]+b)
                if x==y: continue
                if shortlex(x)<shortlex(y): x,y=y,x
                if x not in more:
                    require(len(x)==7 and shortlex(y)<shortlex(x) and
                            play(identity,x)==play(identity,y),'critical pair')
                    more[x]=y
    return list(more.items())


def census(radius=6):
    tables()
    require(all(key(f)==key(solved) for f in frames),'frame roots')
    rules=discover(6)
    rules+=critical(rules)
    bad={a for a,b in rules}
    prefixes={w[:j] for w in bad for j in range(1,len(w))}
    print('rules',Counter(map(len,bad)),flush=True)

    @cache
    def nxt(q,m):
        if q and not allow[16*q[-1]+m]: return None
        w=q+bytes([m])
        if w in bad or w[-5:] in bad or w[-6:] in bad: return None
        while len(w)>1 and w not in prefixes: w=w[1:]
        return w

    seen={key(solved)}
    # Keep the actual reached row, never the canonical row, to preserve
    # the fixed lexicographic order of continuation letters.
    frontier=[(solved,b'')]
    bounds=[1]
    for depth in range(1,radius+1):
        layer=[]
        for x,q in frontier:
            for m in ORDER:
                r=nxt(q,m)
                if r is None: continue
                y=bytes(MOVE[m](x))
                k=key(y)
                if k in seen: continue
                seen.add(k)
                layer.append((y,r))
        frontier=layer
        bounds.append(len(frontier))
        print('exact',depth,bounds[-1],flush=True)
    require(bounds[:6]==[1,1,6,56,726,9341],'independent small ball')
    # Every canonical orbit key through depth six must also be reached by
    # the plain, unrestricted one-turn extensions of the previous ball.
    # This check uses all moves, independent of the word automaton.
    from twist_ball import ball
    upper,_=ball(radius-1)
    require({key(bytes(g(x))) for g in MOVE for x in upper}|upper==seen,'full ball')
    counts=Counter(q for x,q in frontier)
    for d in range(radius+1,12):
        more=Counter()
        for q,n in counts.items():
            for m in ORDER:
                r=nxt(q,m)
                if r is not None: more[r]+=n
        counts=more
        bounds.append(sum(counts.values()))
        print('bound',d,bounds[-1],flush=True)
    require(sum(bounds)==46162240879,'radius estimate changed')
    print('cumulative',sum(bounds))


if __name__=='__main__': census()
