"""Local counts and cheap tests only. No shell enumeration or evidence writes."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from six_half import CASES,half,perm,G,K,kmap,step,moves
from model import require
from inverse_six_test import conjugate

def check():
    t=CASES[1074]
    _,k,_,_,_=half(perm(t))
    rows=[[G.index((p,c)),*(x^8 for x in conjugate(p))] for p,c in K if kmap(p,c) in k]
    require(len(rows)==24,'K0 frames')
    opposite=[7,6,3,2,5,4,1,0]
    require(all((a==b or opposite[a]==b)==(step(moves[a],moves[b])==step(moves[b],moves[a]))
                for a in range(8) for b in range(8)),'actual axis pairs')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'check'
        subprocess.run(['c++','-std=c++17','-O2',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        subprocess.run([exe],input=''.join(' '.join(map(str,r))+'\n' for r in rows),
                       text=True,check=True)
    # Enumerate the middle 4..7 axes between the two radius-8 cuts.
    # Normal runs have length at most two. Require both exposed ends
    # to be off-axis and both extension costs 2 or 3.
    total=0
    for n in range(4,8):
        for w in product(range(4),repeat=n):
            if any(w[j]==w[j+1]==w[j+2] for j in range(n-2)):continue
            total+=1
            require(any(a+b<=n and n-a-b<=2 and axis!=w[a-1] and axis!=w[n-b]
                        and all(m==axis for m in w[a:n-b])
                        for a,b,axis in product((2,3),(2,3),range(4))),'missed middle')
    print('central axis patterns',total)

def cost():
    n=39702508
    runs=[(1000579313,3026533153,34.0429-3.57608),
          (1374583238,4686241235,55.5587-4.2252)]
    for rho in [1,4]:
        rate=sum(rho*l+r for l,r,s in runs)/sum(s for l,r,s in runs)
        print('build weight',rho,'effective weighted rows/sec',round(rate))
        for label,l,r in [('unpruned 23',4096,65536),
                          ('normal 23',2688,34752),
                          ('inward 23',2328,30096),
                          ('axis 20-23',4344,4344),
                          ('axis + inward 20-23',3762,3762)]:
            print(label,'nominal rows',(l+r)*n,'projection hours',round((l*rho+r)*n/rate/3600,2))

if __name__=='__main__':
    check()
    cost()
