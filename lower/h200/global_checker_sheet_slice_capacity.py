"""Priced upper per prefix/seam/order/frame on one named free slice.

A acts faithfully on the selected R palette. With a fixed prefix, seam
and trits, a target R palette determines at most one A core if its
transporter is free. The other core has at most 11,520 choices.
"""
from collections import Counter
from time import monotonic
import json
from global_checker_route import A,B,End

def main():
    start=monotonic()
    a,b=End(A),End(B)
    amin=[min(a.depth[81*c+i] for c in range(11520)) for i in range(81)]
    bh=[Counter(b.depth[81*d+j] for d in range(11520)) for j in range(81)]
    n=1019744590233600000
    out=[];grammar=[]
    for D in (21,23):
      for p in range(D+1):
        cap=sum(nc for i in range(81) for j in range(81)
                for d,nc in bh[j].items() if p+amin[i]+d<=D)
        out.append(dict(budget=D,charged_prefix_and_seam=p,
            upper_per_unit=cap,units_for_10pct=(n+10*cap-1)//(10*cap) if cap else None,
            units_for_50pct=(n+2*cap-1)//(2*cap) if cap else None,
            units_for_full=(n+cap-1)//cap if cap else None))
    for D in (21,23):
        caps={r['charged_prefix_and_seam']:r['upper_per_unit']
              for r in out if r['budget']==D}
        for seam in ('empty','empty_or_any_BA'):
            total=0;rows=[]
            for k in range(D+1):
                words=1 if k==0 else 16*14**(k-1)
                total+=24*words*(caps[k]+(64*caps.get(k+2,0)
                                         if seam=='empty_or_any_BA' else 0))
                rows.append(dict(max_prefix=k,upper=total))
            grammar.append(dict(budget=D,seam=seam,rows=rows,
                first_not_vetoed={str(pct):next((r['max_prefix'] for r in rows
                    if 100*r['upper']>=pct*n),None) for pct in (10,50,100)}))
    return dict(named_slice_population=n,unpriced_upper_per_unit=81**2*11520,
        rows=out,grammar=grammar,seconds=round(monotonic()-start,3),
        scope='Upper for free active-palette sheets only. A unit fixes the '
              'prefix, seam, order and goal frame, and permits all trits. '
              'Price minima ignore reachability and overlap; no coverage is asserted.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
