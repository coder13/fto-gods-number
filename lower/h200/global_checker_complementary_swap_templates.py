"""Find charged swapped-turn templates whose discrepancy is a center 3-cycle.

For a=m n t, b=n m t, require a h b^-1 to fix all but three center
sites, with h in the labelled B group. Its corner and edge projections
force h uniquely, so no B-group enumeration per template is needed.
"""
from collections import Counter
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from global_checker_complementary_triple import ball
from model import identity,moves,play


def main():
    start=monotonic()
    b=End(B)
    ci={p[:24]:i for i,p in enumerate(b.core)}
    ti={p[24:36]:i for i,p in enumerate(b.trit)}
    misses10=[mul(b.core[c],b.trit[t]) for c in range(11520) for t in range(81)
              if b.depth[81*c+t]>10]
    bad10={mul(y,inv(x)) for x in misses10 for y in misses10}
    tails=ball(identity,2)
    found={}
    counts=Counter()
    for m,pm in enumerate(moves):
        for n,pn in enumerate(moves):
            if m%8==n%8 or mul(pm,pn)==mul(pn,pm):continue
            for t,w in tails.items():
                a=mul(mul(pm,pn),t); z=mul(mul(pn,pm),t)
                h0=mul(inv(a),z)
                c,j=ci.get(h0[:24]),ti.get(h0[24:36])
                if c is None or j is None:continue
                h=mul(b.core[c],b.trit[j])
                delta=mul(a,mul(h,inv(z)))
                support=tuple(i for i in range(60) if delta[i]!=i)
                if len(support)!=3 or min(support)<36:continue
                if h in bad10:continue
                counts[len(w)]+=1
                key=(delta,h)
                row=(m,n,w)
                if key not in found or len(w)<len(found[key][2]):found[key]=row
    bylength=Counter(len(w) for _,_,w in found.values())
    rows=[dict(delta=d.hex(),offset=h.hex(),moves=[m,n,*w],tail_length=len(w))
          for (d,h),(m,n,w) in found.items()]
    rows.sort(key=lambda r:(r['tail_length'],r['moves'],r['offset']))
    return dict(tail_depth=2,passing_templates_by_tail_length=dict(counts),
        distinct_delta_offset_pairs=len(found),distinct_pairs_by_tail_length=dict(bylength),
        distinct_deltas=len({d for d,h in found}),distinct_offsets=len({h for d,h in found}),
        templates=rows,seconds=round(monotonic()-start,3),
        scope='All noncommuting signed pairs m,n and labelled tails ≤2; h is '
              'forced by corner/edge projections. Only 3-cycle discrepancies '
              'with a 10/10-safe B offset are retained. No coverage union counted.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
