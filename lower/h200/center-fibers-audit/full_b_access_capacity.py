"""Upper bound for access to the one frozen full B orbit and its images."""
from pathlib import Path
from math import factorial
import json
import random
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import allow,group_actions,identity,moves,play,step


def normal(word):
    word=list(word)
    while True:
        for i in range(len(word)-1):
            a,b=word[i:i+2]
            f,g=a%8,b%8
            if f==g:
                exponent=((1 if a<8 else 2)+(1 if b<8 else 2))%3
                word[i:i+2]=[] if exponent==0 else [f if exponent==1 else f+8]
                break
            if f>g and step(moves[a],moves[b])==step(moves[b],moves[a]):
                word[i],word[i+1]=b,a
                break
        else:
            return word


def main():
    # A minimal word can have no same-face neighbors. Adjacent commuting
    # moves can be sorted by face, preserving the labelled action and length.
    for a in range(16):
        for b in range(16):
            expected=(a%8!=b%8 and
                (a%8<b%8 or step(moves[a],moves[b])!=step(moves[b],moves[a])))
            assert bool(allow[16*a+b])==expected
    rng=random.Random(20270107)
    for _ in range(1000):
        w=[rng.randrange(16) for _ in range(rng.randrange(31))]
        v=normal(w)
        assert len(v)<=len(w) and play(identity,v)==play(identity,w)
        assert all(allow[16*a+b] for a,b in zip(v,v[1:]))
    # The native paired actions are bijections on both positions and labels.
    group=group_actions()
    assert len(group)==576
    assert all(bytes(sorted(p))==identity and bytes(sorted(c))==identity
               for p,c in group)
    # The Lean symmetry index is Fin 12 × Fin 48.
    symmetry_count=12*48
    orbit=11520*81
    slice_size=11520*(factorial(12)//2)*369600
    assert orbit==933120 and slice_size==1019744590233600000
    v=[1]*16
    words=[1,16]
    for d in range(2,10):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        words.append(sum(v))
    rows=[]
    for k in range(10):
        n=sum(words[:k+1])*symmetry_count*orbit
        rows.append(dict(access_radius=k,normal_words=sum(words[:k+1]),
            global_upper=n,one_slice_fraction_upper=n/slice_size,
            equal_size_orbits_needed_at_least=(slice_size+n-1)//n))
    print(json.dumps(dict(orbit=orbit,symmetries=symmetry_count,
        one_slice=slice_size,word_counts_by_depth=words,rows=rows,
        scope='Fixed 933120-state orbit with uniform 16-turn certificate, '
              'arbitrary access of at most k moves, and 576 paired images. '
              'Each word, symmetry and endpoint has at most one preimage. '
              'Counts over all states, hence also upper bounds any one slice. '
              'The k=8,9 rows do not give a 23-turn guarantee. '
              'Assumes the project legal-product slice count.'),indent=2))


if __name__=='__main__':
    main()
