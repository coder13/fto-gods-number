"""Screen alternate common endings by conjugating the paired offset.

If a=m n d and b=n m d, replace d by d' and h by
h'=d'^-1 d h d^-1 d'.  Then a' h' b'^-1 = a h b^-1.
Only retain h' in the full labelled B group. No full-state search is used.
"""
from collections import Counter
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from global_checker_complementary_triple import ball
from global_checker_index_trace import reduce_prefix
from model import identity,play,undo


def main():
    start=monotonic()
    path=ROOT/'results/global-checker-complementary-stripe.json'
    d=json.loads(path.read_text())
    h=bytes.fromhex(d['relative_action'])
    w=reduce_prefix((0,)+tuple(undo([int(c,16) for c in d['entries'][0]['solution']])))
    tail=w[-5:]
    p=play(identity,tail)
    D=mul(p,mul(h,inv(p)))
    b=End(B)
    ci={p[:24]:i for i,p in enumerate(b.core)}
    ti={p[24:36]:i for i,p in enumerate(b.trit)}
    def ix(p):
        c,t=ci.get(p[:24]),ti.get(p[24:36])
        if c is None or t is None or mul(b.core[c],b.trit[t])!=p:return None
        return 81*c+t
    def perm(i):
        c,t=divmod(i,81)
        return mul(b.core[c],b.trit[t])
    misses=[perm(i) for i,d in enumerate(b.depth) if d>9]
    assert len(misses)==2489
    variants={}; tested=0
    for u,uw in ball(identity,2).items():
        for v,vw in ball(identity,3).items():
            p=mul(u,v); hh=mul(inv(p),mul(D,p)); tested+=1
            if ix(hh) is None:continue
            word=uw+vw
            if hh not in variants or len(word)<len(variants[hh]):
                variants[hh]=word
    rows=[]
    for hh,word in variants.items():
        hi=inv(hh)
        bad=sum(b.depth[ix(mul(hi,u))]>9 for u in misses)
        rows.append(dict(offset=hh.hex(),tail=''.join(format(m,'x') for m in word),
                         length=len(word),misses_9_9=bad))
    rows.sort(key=lambda r:(r['length'],r['misses_9_9'],r['offset']))
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),original_tail=list(tail),
        projected_joins=tested,distinct_B_offsets=len(rows),
        histogram=sorted(Counter((r['length'],r['misses_9_9']) for r in rows).items()),
        variants=rows,seconds=round(monotonic()-start,3),
        scope='All distinct B offsets obtainable by conjugating the original '
              'common tail with a word of length ≤5. Exact labelled membership '
              'and 9/9 miss counts; no new block coverage is counted here.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
