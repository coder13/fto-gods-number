"""Optimistic capacity of prefix plus two priced checkerboard cores."""
from collections import Counter
from fractions import Fraction
from time import monotonic
import json
from global_checker_route import A,B,End

def main():
    start=monotonic()
    a,b=End(A),End(B)
    n=376897600550338560000000
    out=[]
    for mode in ('zero_trits','all_trits'):
        if mode=='zero_trits':
            ha=Counter(a.depth[81*c] for c in range(11520))
            hb=Counter(b.depth[81*c] for c in range(11520))
        else:
            ha=Counter(a.depth);hb=Counter(b.depth)
        suffix=Counter()
        for d,x in ha.items():
          for e,y in hb.items():suffix[d+e]+=x*y
        for budget in (21,23):
            upper=0;rows=[]
            for prefix in range(budget+1):
                words=1 if prefix==0 else 16*14**(prefix-1)
                # Same-face neighbors can be combined inside the prefix.
                # A factor of 24 allows both orders and all goal frames.
                upper+=24*words*sum(v for d,v in suffix.items() if d<=budget-prefix)
                rows.append(dict(max_prefix=prefix,upper=upper,
                                 percent=round(float(Fraction(100*upper,n)),8)))
            out.append(dict(mode=mode,budget=budget,rows=rows,
                first_not_ruled_out_10=next((r['max_prefix'] for r in rows if 10*r['upper']>=n),None),
                first_not_ruled_out_50=next((r['max_prefix'] for r in rows if 2*r['upper']>=n),None)))
    return dict(universe=n,rows=out,seconds=round(monotonic()-start,3),
        scope='Multiplicity upper using all same-face-reduced prefix spellings, '
              'both suffix orders and 12 frames. Not a coverage estimate. '
              'All-trits mode allows full checkerboard subgroup elements.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
