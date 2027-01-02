"""Direct positive controls for the factorized inverse-ball intersection count."""
from time import perf_counter
import json
from family_wave_inverse_ball_algebra import Factors, ball_count, mul, solved, identity, require
from global_checker_route import A,B
from model import moves

def main():
    a,b=Factors(A),Factors(B);out=[]
    for label,d,h in [('self',a,identity),('A generator',a,moves[A[0]]),
                      ('A/B identity',b,identity)]:
        t=perf_counter();n,_,_=ball_count(a,d,h);algebra=perf_counter()-t
        t=perf_counter();direct=0
        for k,depth in enumerate(a.end.depth):
            if depth>10:continue
            y=mul(mul(a.sc[k//81],a.it[k%81]),h);r=d.rank(y)
            direct+=r is not None and d.end.depth[r]<=10
        require(n==direct,label)
        out.append(dict(control=label,count=n,algebra_s=algebra,direct_s=perf_counter()-t))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
