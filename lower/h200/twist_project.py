"""Measure projected-key collisions after canonicalization, never before it."""
from pathlib import Path
import subprocess
from random import Random
from tempfile import TemporaryDirectory
from twist_ball_fast import model
from body_census import A,B
from model import corner_tree,require


def matrix():
    # Rejection sample uniformly from invertible 70-by-70 matrices
    # under uniform draws. The fixed seed is for reproducible tests.
    rng=Random(1703)
    pivots={}
    while len(pivots)<70:
        x=v=rng.getrandbits(70)
        while x and x.bit_length() in pivots:
            x^=pivots[x.bit_length()]
        if x:
            pivots[x.bit_length()]=x
            yield v>>64
            yield v%(1<<64)


def run():
    codes=sorted(int(''.join(str(x[i]) for i in range(24) if i%4<2),8) for x in corner_tree())
    require(len(set(codes))==11520,'corner code')
    data=model()+' '.join(map(str,[*sorted(A),*sorted(B),*codes,*matrix()]))+'\n'
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'project'
        subprocess.run(['c++','-std=c++17','-O3',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        for depth in (4,5,6):
            subprocess.run([exe],input=str(depth)+'\n'+data,text=True,check=True)


if __name__=='__main__': run()
