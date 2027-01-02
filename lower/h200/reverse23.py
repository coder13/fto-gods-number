"""Check reverse triple masks and compare raw site actions through depth four."""
from itertools import product
from model import identity, moves, play, require, seconds, stabilizer, step, frames
from prefix23 import checked, words
from run import ways


def audit():
    group,first=stabilizer('-')
    require(first==(0,) and len(group)==48,'solved action')
    for p,c in group:
        require(step(c,step(frames[0],p))==frames[0],'frame not fixed')
    pairs=seconds('-')
    require(pairs==(1,3,7,9,11,15),'second moves')
    masks={1:0xfdfd,3:0xf3f3,7:0x0202}
    triples=[(0,b,m) for b in pairs for m in range(16) if masks[b%8]>>m&1]
    require(tuple(i*16+m for _,b,m in triples for i in [pairs.index(b)])==checked('-',3),
            'mask differs from independent prefix audit')
    # Every orbit of raw permutations must have appeared by its true depth.
    # Accumulate rather than comparing exact layers because turns can cancel.
    seen=set()
    transforms=[(p,bytes(p.index(i) for i in identity)) for p,_ in group]
    for d in range(5):
        if d<3:
            layer=[()] if not d else [(0,)] if d==1 else [(0,b) for b in pairs]
        else:
            layer=[t+w for t in triples for w in words(d-3)
                   if not w or normal_join(t[-1],w[0])]
        for path in layer:
            x=play(identity,path)
            seen.update(step(inv,step(x,p)) for p,inv in transforms)
        for path in product(range(16),repeat=d):
            require(play(identity,path) in seen,('missed reverse path',path))
        print('depth',d,'raw paths',16**d,'cumulative site actions',len(seen))
    print('through radius 11',8+sum(ways(t[-1],k) for t in triples for k in range(9)))


def normal_join(a,b):
    return a%8!=b%8 and (a%8<b%8 or step(moves[a],moves[b])!=step(moves[b],moves[a]))


if __name__=='__main__':
    audit()
