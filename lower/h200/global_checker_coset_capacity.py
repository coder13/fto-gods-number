"""Upper envelope for one final tail per checkerboard block and edge coset."""
from itertools import accumulate, product
from math import factorial
from pathlib import Path
from subprocess import check_output, check_call
from tempfile import TemporaryDirectory
from global_checker_arrival_cosets import layers, BF
from global_checker_blocks import end_counts
from global_checker_cells import HIST
from model import moves, identity, play, group_actions, step

def audit():
    assert set(BF)=={3,4,6,7}
    # Full labelled conjugacy carries the balls and edge cosets to side A.
    for p,_ in group_actions():
        inv=bytes(p.index(i) for i in identity)
        perm=[step(step(inv,m),p) for m in moves]
        if set(perm)==set(moves) and {moves.index(perm[f])%8 for f in BF}==set(range(8))-set(BF):
            assert sorted(p[24:36])==list(range(24,36))
            break
    else: raise ValueError('no side swap')
    trits=[play(identity,[f+8*(d-1) for f,d in zip(BF,ds) if d])
           for ds in product(range(3),repeat=4)]
    assert len({t[24:36] for t in trits})==81
    data=' '.join(str(i-24) for m in moves for i in m[24:36])
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'layers'
        check_call(['c++','-O3','-std=c++17',Path(__file__).with_name('global_checker_tail_layers.cpp'),'-o',exe])
        counts=list(map(int,check_output([exe],input=data.encode()).split()))
    assert counts[:7]==layers(6,trits)
    assert counts==[1,8,72,608,4452,29326,166324,692253]
    # Charge all more distant cosets at length 8, even unreachable ones.
    counts.append(factorial(12)//2//81-sum(counts))
    balls=list(accumulate(HIST))
    n=11520*(factorial(12)//2)*369600**2//12
    total=0
    print('tail envelope',counts,'population',n)
    for i,v in enumerate(end_counts(11)):
        price=sum(y*balls[min(11,23-i-l)] for l,y in enumerate(counts))
        total+=v*price
        print(i, price, total, 2*total/n)
        if i==10:
            assert 2*total<n
            gap=n-2*total
            print('missing at least',gap,'extra block-tail offers at least',(gap+balls[-1]-1)//balls[-1])
    assert total>n
if __name__=='__main__': audit()
