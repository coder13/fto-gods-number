"""Reconstruct the prefix census from signed axis permutations on 72 sites."""
from functools import lru_cache
from operator import itemgetter
from itertools import permutations, product
from positive import stickers32 as geo, convert
from model import require, step, solved, play, allow, seconds
from run import parse
from symmetric import make
from prefix23 import checked


@lru_cache(1)
def frame_actions(turns):
    # Only the move table and fixed solved frames enter this calculation.
    # Compare every new body against these 576 actions separately.
    # A signed permutation of axes sends each triangular face to a face.
    # For each spatial symmetry try all color relabelings taking the
    # solved endpoint into one of the twelve allowed frames.
    goals={step(geo.SOLVED,r) for r in geo.frames()}
    names={v:k for k,v in enumerate(turns)}
    result=[]
    for perm in permutations(range(3)):
        for signs in product([-1,1],repeat=3):
            p=bytes(geo.INDEX[tuple(signs[j]*v[perm[j]] for j in range(3))]
                    for v in geo.POINTS)
            inv=bytes(p.index(i) for i in range(72))
            source=step(geo.SOLVED,p)
            rename=bytes(names[step(inv,step(m,p))] for m in turns)
            for goal in goals:
                colors=bytes(goal[source.index(i)] for i in range(8))
                def act(x):
                    return step(colors,step(x,p))
                require(act(geo.SOLVED)==goal and {act(y) for y in goals}==goals,'frame action')
                result.append((p,colors,rename))
    require(len(result)==576,'physical action count')
    return tuple(result)


def symmetries(turns, start):
    body=convert.project(start)[24:]
    for p,colors,rename in frame_actions(tuple(turns[i] for i in range(16))):
        # convert.project records every center individually. The three
        # center stickers of the first face must be unchanged. Only a
        # complete projected-body comparison can admit an action.
        if (colors[start[p[6]]]!=start[6] or colors[start[p[7]]]!=start[7]
                or colors[start[p[8]]]!=start[8]):
            continue
        if convert.project(step(colors,step(start,p)))[24:]==body:
            yield rename


def minima(turns,actions,depth,first_numeric=False):
    # Enumerate all 16^d words in face-first order. Mark the entire
    # conjugacy orbit of each new site permutation, including at depths
    # below d. The first occurrence of each orbit is its least word.
    seen=set()
    order=[m for face in range(8) for m in (face,face+8)]
    # Apply the exact site permutations in the written order. Keep all
    # 72 site labels distinct even where the sticker colors coincide.
    sites=bytes(range(72))
    moves=tuple(itemgetter(*turns[m]) for m in range(16))
    def effect(w):
        row=sites
        for m in w:
            row=moves[m](row)
        return bytes(row)
    for d in range(depth+1):
        layer=set()
        alphabet=([range(16)]+[order]*(d-1)) if d and first_numeric else [order]*d
        for w in product(*alphabet):
            if effect(w) in seen:
                continue
            layer.add(w)
            for t in actions:
                seen.add(effect(t[m] for m in w))
        yield layer


def main(base=None):
    require(__debug__,'enable assertions')
    turns={convert.move(k):bytes(v) for k,v in geo.moves().items()}
    for i,j in product(range(16),repeat=2):
        a,b=turns[i],turns[j]
        commute=step(a,b)==step(b,a)
        require(bool(allow[16*i+j])==(i%8!=j%8 and (not commute or i%8<j%8)),
                'normal order')
    if base is None:
        base=make()
    start=geo.SOLVED
    for m in parse(base):
        start=step(start,turns[m])
    require(convert.project(start)==play(solved,parse(base)),'body replay')
    group=set(symmetries(turns,start))
    reverse=set(symmetries(turns,geo.SOLVED))
    require(len(group)==48 and group==reverse,'physical turn action')
    layers=list(minima(turns,group,4))
    require(layers[1]=={(0,)} and layers[2]=={(0,b) for b in seconds(base)},'short paths')
    for d in (3,4):
        paths=[(0,b)+tail for b in seconds(base) for tail in product(range(16),repeat=d-2)
               if d==3 or allow[16*tail[0]+tail[1]]]
        actual={paths[i] for i in checked(base,d)}
        require(layers[d]<=actual,('missed physical orbit',layers[d]-actual))
        print('length',d,'physical minima',len(layers[d]),'retained',len(actual))
    print('all short prefixes and 256 adjacent pairs checked')


if __name__=='__main__':
    main()
