"""Necessary per-coset tail multiplicity with independent spelling and path caps."""
from collections import Counter
from itertools import accumulate, product
from math import factorial
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_arrival_cosets import BF
from global_checker_blocks import end_counts
from global_checker_cells import HIST
from model import identity, moves, play

N = 11520 * (factorial(12)//2) * 369600**2 // 12
V = end_counts(23)
BALL = list(accumulate(HIST))
COSETS = factorial(12)//2//81

def census():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'layers'
        run(['c++','-std=c++17','-O3',Path(__file__).with_name('global_checker_tail_layers.cpp'),'-o',exe],check=True)
        data=' '.join(str(x-24) for p in moves for x in p[24:36])
        r=run([exe,'paths'],input=data,capture_output=True,text=True,check=True)
    counts=list(map(int,r.stdout.split()))
    assert counts==[1,8,72,608,4452,29326,166324,692253]
    hist=[Counter() for _ in counts]
    for line in r.stderr.splitlines():
        d,n,f=map(int,line.split())
        hist[d][n]+=f
    assert [sum(h.values()) for h in hist]==counts
    # Independent unpruned enumeration and raw edge relabelling through 3.
    left=[bytes(play(identity,[f+8*(d-1) for f,d in zip(BF,ds) if d]))+bytes(range(60,256))
          for ds in product(range(3),repeat=4)]
    seen=set()
    for d in range(4):
        paths=Counter()
        for w in product(range(16),repeat=d):
            e=play(identity,w)[24:36]
            key=min(e.translate(t) for t in left)
            if key not in seen: paths[key]+=1
        assert Counter(paths.values())==hist[d]
        seen.update(paths)
    return hist

def envelope(hist,m):
    # Slots released at the earliest admissible length. Each coset gets
    # at most m slots, but only its shortest paths can arrive at distance d.
    release=[0]*24
    for d,h in enumerate(hist):
        for paths,f in h.items():
            first=min(m,paths)
            release[d]+=first*f
            release[d+1]+=(m-first)*f
    release[8]+=m*(COSETS-sum(sum(h.values()) for h in hist))
    assert sum(release)==m*COSETS
    pending=0
    for l,r in enumerate(release):
        pending+=r
        take=min(pending,V[l])
        yield take
        pending-=take

def capacity(hist,k,m):
    return 2*sum(y*sum(V[i]*BALL[min(11,23-i-l)] for i in range(min(k,23-l)+1))
                 for l,y in enumerate(envelope(hist,m)))

if __name__=='__main__':
    hist=census()
    print('unique shortest', [h[1] for h in hist])
    for k in range(12):
        lo,hi=0,1
        while capacity(hist,k,hi)<N: hi*=2
        while hi-lo>1:
            mid=(hi+lo)//2
            if capacity(hist,k,mid)<N: lo=mid
            else: hi=mid
        a,b=capacity(hist,k,lo),capacity(hist,k,hi)
        assert a<N<=b
        print(k,hi,a,b,round(a/N,8))
    assert capacity(hist,10,1)==2*14306263552894595535360
