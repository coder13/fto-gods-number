"""Test two-turn entrances into verified ledgers with local face relations."""
from collections import Counter
from functools import lru_cache
import gzip
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import moves, identity, play, step, frames, corner_tree
from neighbor_seeds import simplify_neighbor, COMMUTES

@lru_cache(None)
def reduce(w):
    stack=[]
    for m in w:
        if stack and stack[-1]%8 == m%8:
            if stack[-1]==m: stack[-1]=m^8
            else: stack.pop()
        elif len(stack)>=2 and COMMUTES[stack[-1]][m] and stack[-2]%8==m%8:
            if stack[-2]==m: stack[-2]=m^8
            else: del stack[-2]
        else:
            stack.append(m)
    return tuple(stack)

@lru_cache(None)
def candidates(prefix, length):
    hits=[]
    for a in range(16):
        for b in range(16):
            # Prefix is the beginning of the solving word from the neighbour.
            w=(a,b)+prefix
            v=reduce(w)
            if len(v)+length-len(prefix)>23:
                continue
            # The existing propagation rule can be applied twice if the
            # intermediate word still has length at most 23. Pad only for
            # the eligibility test, which reads the first two moves.
            padded=prefix+(0,)*(length-len(prefix))
            one=simplify_neighbor(b,padded,True)
            if one is not None and simplify_neighbor(a,one,True) is not None:
                continue
            assert play(identity,(a,b)+prefix)==play(identity,v)
            hits.append((a,b,v))
    return hits

def main():
    counts=Counter()
    corners=sorted(corner_tree())
    for path in sorted((ROOT/'lower/h200/results/neighbors-20261231').glob('*.txt.gz')):
        with gzip.open(path,'rt') as f:
            tag,body=f.readline().split()
            assert tag=='FTO1'
            body=bytes.fromhex(body)
            words=f.read().splitlines()
        assert len(words)==len(corners)
        for corner,line in zip(corners,words):
            w=tuple(int(c,16) for c in line)
            state=corner+body
            assert len(w)<=23 and play(state,w) in frames
            # Retain three initial turns and leave the remaining suffix intact.
            for a,b,v in candidates(w[:3],len(w)):
                # The cached identity-action equality proves the splice for this state.
                sol=v+w[3:]
                assert len(sol)<=23
                counts[len(w)]+=1
    print('verified new two-turn word/entrance pairs by source length',sorted(counts.items()))

if __name__=='__main__':
    main()
