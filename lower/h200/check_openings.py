"""Check every short opening orbit in the independent 72-sticker model."""
from itertools import product
from geometry_audit import symmetries,minima,geo,convert
from model import require,step,solved,play,allow,stabilizer
from run import parse,prefix_count
from orbit_prefix import openings
from pathlib import Path
from functools import lru_cache
import sys

turns={convert.move(k):bytes(v) for k,v in geo.moves().items()}

@lru_cache(None)
def shortest(actions):
    return list(minima(turns,actions,4,first_numeric=True))

@lru_cache(None)
def reduced(base):
    """Keep the least four-turn representatives plus the short-hit shard.

    For a shortest solution over all images of a corner under the starting
    body stabilizer, minimize its first turn numerically and each subsequent
    turn by face then direction. A shorter equivalent transformed prefix
    shortens the entire solution. An equally long earlier prefix contradicts
    minimality, irrespective of adjacency at the cut. Thus an essential
    prefix occurs in the physical minima. The normal suffix obeys allow.
    """
    start=geo.SOLVED
    for m in parse(base): start=step(start,turns[m])
    require(convert.project(start)==play(solved,parse(base)),'body replay')
    actions=tuple(sorted(set(symmetries(turns,start))))
    require(actions and len(actions)==len(stabilizer(base)[0]),'physical group')
    # Compare the native and physical models for this body before
    # sharing a census. Equal group size alone is insufficient.
    count=prefix_count(dict(base=base,pair=False,orbit=True,split=4))
    return checked_ids(actions,stabilizer(base)[1],count,openings(base))

@lru_cache(None)
def checked_ids(actions,representatives,count,retained):
    # All inputs to the short-word proof are immutable. Families with
    # identical inputs can also share the resulting tuple of shard IDs.
    layers=shortest(actions)
    first=sorted(w[0] for w in layers[1])
    require(tuple(first)==representatives,'first turns')
    for i,j in product(range(16),repeat=2):
        a,b=turns[i],turns[j]
        commute=step(a,b)==step(b,a)
        require(bool(allow[16*i+j])==(i%8!=j%8 and (not commute or i%8<j%8)),
                'normal order')
    for d in (1,2,3):
        require(all(w[0] in first and all(allow[16*a+b] for a,b in zip(w[1:],w[2:]))
                    for w in layers[d]),'short word missing')
    paths=[(m,a,b,c) for m in first for a,b,c in product(range(16),repeat=3)
           if allow[16*a+b] and allow[16*b+c]]
    require(len(paths)==count,'shard count')
    require(0 in retained and layers[4]<={paths[i] for i in retained},'lost opening')
    ids=tuple(i for i,w in enumerate(paths) if i==0 or w in layers[4])
    require(set(ids)<=set(retained),'not a subset')
    return ids,len(actions),len(layers[4]),len(retained)

def physical(base):
    return reduced(base)[1:]

if __name__=='__main__':
    catalogue=Path(sys.argv[1]).read_text().splitlines()
    for i in map(int,sys.argv[2:]):
        require(i>=31,'expected additional family')
        print(i,*physical(catalogue[i-31].split()[2]),flush=True)
