"""Global multiplicity upper bounds for a bounded number of checkerboard runs."""
from collections import Counter
from fractions import Fraction
from math import factorial
from time import monotonic
import json
from global_checker_route import A,B,End

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ha,hb=Counter(a.depth),Counter(b.depth)
    assert ha==hb and sum(ha.values())==933120
    # Legal-product premise: independent corner, even edge, and two
    # balanced-center coordinates in one fixed physical frame.
    n=11520*(factorial(12)//2)*369600**2
    assert n==376897600550338560000000
    p=Counter({0:1})
    nonidentity=ha.copy()
    del nonidentity[0]
    exact=Counter({0:1})
    cumulative=Counter()
    rows=[]
    for runs in range(1,8):
        q=Counter()
        for x,u in p.items():
            for y,v in ha.items():q[x+y]+=u*v
        p=q
        assert sum(p.values())==933120**runs
        next_exact=Counter()
        for x,u in exact.items():
            for y,v in nonidentity.items():next_exact[x+y]+=u*v
        exact=next_exact
        cumulative.update(exact)
        assert sum(exact.values())==933119**runs
        if runs<4:continue
        for budget in (21,23):
            # Two choices of first side and twelve possible goal frames.
            upper=24*sum(v for d,v in p.items() if d<=budget)
            tightened=12+24*sum(v for d,v in cumulative.items() if d<=budget)
            assert tightened<=upper
            ratio=Fraction(tightened,n)
            rows.append(dict(runs=runs,budget=budget,
                padded_representations=upper,representations=tightened,universe=n,
                fraction=str(ratio),percent=round(100*float(ratio),8)))
    return dict(histogram=dict(sorted(ha.items())),rows=rows,
                seconds=round(monotonic()-start,3),
                scope='Upper bounds on distinct fixed-frame visible states covered '
                      'by at most k alternating checkerboard runs, counting all '
                      'representations and all 12 goal frames. Legal-product '
                      'census and native subgroup BFS are computational premises. '
                      'An upper bound above 100% is inconclusive.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
