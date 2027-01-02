"""Offline edge-incidence count and whole-axis join checks for 31 and 32."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from six_graph import lift_rows
from twist_packed import model

def count():
    with TemporaryDirectory() as d:
        tmp=Path(d)
        subprocess.run(['c++','-std=c++17','-O3',Path(__file__).with_suffix('.cpp'),'-o',tmp/'count'],check=True)
        model(tmp)
        with (tmp/'model').open('ab') as f:
            f.write(b''.join(lift_rows()))
        subprocess.run([tmp/'count'],cwd=tmp,check=True)

from model import moves,play,step,solved,require
from six_lifts import translate
from six_supergroup import CASES
from itertools import product
from collections import defaultdict

def test():
    # Independent full 60-site test. Use real target translations on one
    # scrambled row. No quotienting or use of the graph for this check.
    axes=[(a,b) for a in range(8) for b in range(a+1,8)
          if step(moves[a],moves[b])==step(moves[b],moves[a])]
    require(len(axes)==4 and len(set(sum(axes,())))==8,'commuting pairs')
    x=play(solved,[0,2,5,8,1,9,3,4,12])
    for i,t in CASES.items():
        start=translate(t,x)
        expect={start}
        for _ in range(3):
            expect|={step(y,m) for y in expect for m in moves}
        actual=set()
        for a,b in axes:
            ext=[()]+[(m,) for m in range(16) if m%8 not in (a,b)]
            phases=[u+v for u,v in product([(),(a,),(a+8,)],[(),(b,),(b+8,)])]
            # Choose a common basis among nine raw rows. Phase coordinates
            # are distances from each endpoint to that same basis.
            incidence=defaultdict(list)
            for w in ext:
                z=translate(t,play(x,w))
                row,j=min((play(z,p),j) for j,p in enumerate(phases))
                incidence[row].append((j,len(w)))
            for row,left in incidence.items():
                for k,p in enumerate(phases):
                    z=play(row,[m^8 for m in reversed(p)])
                    for v in ext:
                        if any(ell+len(v)+(j//3!=k//3)+(j%3!=k%3)<=3 for j,ell in left):
                            actual.add(play(z,[m^8 for m in v]))
        require(actual==expect,'wrong axis join set')
        print(i,'all raw endpoints at distance <=3 matched',len(actual))

if __name__=='__main__':
    test()
    count()
