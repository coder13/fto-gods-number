"""Decide which whole templates to scan. Differential checks use actual scrambles."""
from collections import Counter
from functools import cache
from itertools import product
import json
from random import Random
from body_census import check_reachability
from global_pair_types import ACTIONS, CODES, SIDES, change, kind, mass, schedule
from global_pair_test import edge
from model import play, require, solved, step, undo
from six_inverse_count import inverse
from prefix23 import words


def signature(x):
    def labels(s):
        blocks={}
        for j,i in enumerate(s):
            blocks.setdefault(x[i],[]).append(j)
        require(len(blocks)==4 and all(len(b)==3 for b in blocks.values()),'invalid triples')
        return kind(tuple(tuple(b) for b in blocks.values()))
    return tuple(labels(s) for s in SIDES)


@cache
def normal(e):
    # Site action and colour map sorting the edge row. The first may
    # exchange face classes. The latter only changes colour names.
    best=None
    for g,(p,c) in enumerate(ACTIONS):
        if c[24+e[p[24]-24]]!=24:continue
        y=bytes(c[24+e[i-24]]-24 for i in p[24:36])
        if best is None or y<best:best,gs=y,[g]
        elif y==best:gs.append(g)
    return best,tuple(gs)


def select(x):
    e,gs=normal(edge(x))
    s=change(signature(x),CODES[gs[0]])
    a,ig=normal(inverse(e))
    if a<=e:
        b,_=normal(inverse(a))
        require(b==e,'inverse transport')
    else:a,b=e,a
    H=normal(a)[1]
    J=normal(b)[1]
    op=CODES[normal(inverse(a))[1][0]]
    _,_,chosen=schedule(H,J,op,a==b)
    if e==a:return mass(H)[0][s] in chosen
    # For the larger edge, send the signature back to the smaller one.
    return mass(H)[0][change(s,CODES[ig[0]])] not in chosen


def test(depth=4):
    require(__debug__,'assertions required')
    from contextlib import redirect_stdout
    import io
    with redirect_stdout(io.StringIO()):
        check_reachability()
    # All unrestricted endpoints against an enumeration that keeps
    # only normal scrambles on the selected side, preserving both ends.
    counts=Counter()
    actual=set()
    expected=set()
    for n in range(depth+1):
        for w in product(range(16),repeat=n):
            expected.add(play(solved,w))
        for w in words(n):
            x=play(solved,w)
            y=play(solved,undo(w))
            require(signature(x)==signature(y),'inverse signature')
            keep=select(x)
            require(keep or select(y),'uncovered scramble')
            counts['normal']+=1
            if keep:
                counts['kept']+=1
                actual.update((x,y))
    require(expected==actual,'missing endpoint')
    counts['endpoints']=len(actual)
    rng=Random(6661)
    for _ in range(4096):
        w=[rng.randrange(16) for i in range(23)]
        x,y=play(solved,w),play(solved,undo(w))
        require(signature(x)==signature(y),'signature change')
        k=select(x)
        require(k or select(y),'both skipped')
        g=rng.randrange(len(ACTIONS))
        p,c=ACTIONS[g]
        z=step(c,step(x,p))
        require(change(signature(x),CODES[g])==signature(z) and select(z)==k,
                'not invariant under symmetry')
        counts['random23']+=1
        counts['self_skipped']+=int(not k and normal(edge(x))[0]==normal(edge(y))[0])
    require(counts['self_skipped']>0,'no nontrivial test')
    return dict(counts)


if __name__=='__main__':print(json.dumps(test(),indent=2,sort_keys=True))
