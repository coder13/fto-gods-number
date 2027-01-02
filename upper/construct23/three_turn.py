"""Bounded third-turn propagation from verified two-turn splices."""
from collections import Counter
from hashlib import sha256
from operator import itemgetter
from itertools import product
from two_turn import ROOT, candidates, corner_tree, gzip, play, frames, simplify_neighbor
from model import identity

def main():
    pool=[]
    corners=sorted(corner_tree())
    for path in sorted((ROOT/'lower/h200/results/neighbors-20261231').glob('*.txt.gz')):
        with gzip.open(path,'rt') as f:
            _,body=f.readline().split()
            body=bytes.fromhex(body)
            words=f.read().splitlines()
        for c,line in zip(corners,words,strict=True):
            w=tuple(int(x,16) for x in line)
            if len(w)==23:
                state=c+body
                pool.append((sha256(state).digest(),state,w))
    pool.sort()
    import sys
    sample=pool[:int(sys.argv[1]) if len(sys.argv)>1 else 64]
    pairs={(a,b):itemgetter(*play(identity,(b^8,a^8))) for a,b in product(range(16),repeat=2)}
    one=[itemgetter(*play(identity,(m,))) for m in range(16)]
    base=set()
    third={}
    for _,s,w in sample:
        assert play(s,w) in frames
        for b in range(16):
            v=simplify_neighbor(b,w,True)
            if v is not None:
                base.add(bytes(one[b](s)))
                for a in range(16):
                    if simplify_neighbor(a,v,True) is not None:
                        base.add(bytes(pairs[a,b](s)))
        for a,b,v in candidates(w[:3],23):
            x=bytes(pairs[a,b](s))
            sol=tuple(v)+w[3:]
            assert len(sol)<=23
            # Check the actual intermediate witness before propagating it.
            assert play(x,sol) in frames
            base.add(x)
            for m in range(16):
                out=simplify_neighbor(m,sol,True)
                if out is not None:
                    y=bytes(one[m](x))
                    if y not in third:
                        assert len(out)<=23 and play(y,out) in frames
                        third[y]=tuple(out)
    novel=third.keys()-base
    print('sample source rows',len(sample),'of',len(pool))
    print('distinct base',len(base),'third-step results',len(third),
          'additional beyond sample baseline',len(novel))
    print('Scope: exact oriented states in this sample only, excluding other global certificates.')
    return third.keys()-base

if __name__=='__main__': main()
