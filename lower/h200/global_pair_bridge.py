"""Construct compatible even lifts for all pairs of patterns of the same type."""
from collections import Counter
from hashlib import sha256
from itertools import chain
import json
from global_pair_types import FOUR, kind, audit
from model import require, parity
from palette_census import partitions
from six_inverse_count import inverse, compose

ID=bytes(range(12))
HOME=tuple(tuple(range(3*i,3*i+3)) for i in FOUR)


def image(p,part):
    return tuple(sorted(tuple(sorted(p[i] for i in t)) for t in part))


def even(p):
    require(bytes(sorted(p))==ID and not parity(p),'expected even bijection')
    return p


def generators():
    def swap(i,j,k=1):
        p=bytearray(ID)
        p[i:i+k],p[j:j+k]=p[j:j+k],p[i:i+k]
        return bytes(p)
    trans=[swap(i,i+1) for i in range(12) if i%3!=2]
    trans.extend(swap(i,i+3,3) for i in (0,3,6))
    for t in trans[1:]:
        p=even(compose(trans[0],t))
        require(image(p,HOME)==HOME,'not a home symmetry')
        yield p


def bridge():
    # Give every pattern X an even map U_X taking its reference R to X,
    # preserving the unordered home triples. A single map V_R exchanges
    # home and reference for the entire type.
    gens=list(generators())
    maps={}
    refs={}
    exchange={}
    for root in partitions(tuple(range(12))):
        if root in maps:continue
        t=kind(root)
        require(t not in refs,'disconnected type')
        refs[t]=root
        maps[root]=ID
        todo=[root]
        for x in todo:
            for p in gens:
                y=image(p,x)
                if y not in maps:
                    maps[y]=compose(p,maps[x])
                    todo.append(y)
        # Map root to HOME in either parity by swapping two destinations.
        q=bytes(chain.from_iterable(root))
        if parity(q):q=q[1:2]+q[:1]+q[2:]
        q=even(inverse(q))
        y=image(q,HOME)
        require(y in maps and kind(y)==t,'incorrect reverse type')
        v=even(compose(inverse(maps[y]),q))
        require(image(v,root)==HOME and image(v,HOME)==root,'exchange failed')
        exchange[t]=v
    require(len(refs)==12 and len(maps)==15400,'partition coverage')
    for x,u in maps.items():
        even(u)
        require(image(u,HOME)==HOME and image(u,refs[kind(x)])==x,'wrong map')
    return maps,exchange


def lift(x,y,maps,exchange):
    require(kind(x)==kind(y),'different types')
    f=even(compose(maps[y],compose(exchange[kind(x)],inverse(maps[x]))))
    require(image(f,x)==HOME and image(f,HOME)==y,'bad inverse pair')
    return f


def verify():
    sizes=audit()
    maps,exchange=bridge()
    tests=Counter()
    h=sha256()
    for t in sorted(exchange):
        h.update(exchange[t])
        rows=sorted(x for x in maps if kind(x)==t)
        require(len(rows)==sizes[t],'wrong type size')
        for i,x in enumerate(rows):
            h.update(maps[x])
            for y in (x,rows[(i+1)%len(rows)]):
                f=lift(x,y,maps,exchange)
                require(image(inverse(f),HOME)==x,'bad forward')
                tests[t]+=1
    return dict(verified_maps=len(maps),verified_exchanges=len(exchange),replays=sum(tests.values()),
                ordered_pairs_per_palette=sum(n*n for n in sizes.values()),
                map_sha256=h.hexdigest())


if __name__=='__main__':print(json.dumps(verify(),indent=2))
