"""Bound all priced A-U-B-V-A tuples in each selected slice for fixed seams."""
from collections import Counter
from functools import lru_cache
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from model import frames, identity, play


def main():
    start = monotonic()
    a,b = End(A),End(B)
    u,v = (3,0),(0,3)
    s = S[0]
    up,vp = proj(play(identity,u),s),proj(play(identity,v),s)
    ac = [proj(p,s) for p in a.core]
    bt = [proj(p,s) for p in b.trit]
    assert all(proj(p,s)==bytes(range(12)) for p in a.trit+b.core)
    ah = [Counter(a.depth[81*c+t] for t in range(81)) for c in range(11520)]
    bh = [Counter(b.depth[81*c+t] for c in range(11520)) for t in range(81)]
    # The A price histogram depends on its core; both A trits are free choices.
    ah = [tuple(h.get(d,0) for d in range(12)) for h in ah]
    bh = [tuple(sum(n for d,n in h.items() if d<=k) for k in range(12)) for h in bh]
    @lru_cache(10000)
    def paired(h,g):
        out = [0]*23
        for d,n in enumerate(h):
            for e,m in enumerate(g):
                out[d+e] += n*m
        return tuple(out)
    @lru_cache(100000)
    def weight(h,g,j,budget):
        return sum(n*bh[j][min(11,budget-d)] for d,n in enumerate(paired(h,g))
                   if n and d<=budget)
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [bytes.fromhex(o['representative']) for r in plan['rows']
               for o in r['color_orbits']]
    survey = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices']
    full = 369600*11520*239500800
    rows = []
    for rid,(target,r) in enumerate(zip(targets,survey,strict=True)):
        w = tuple(int(c,16) for c in r['anchor_word'])
        x = play(frames[r['anchor_frame']],w)
        xs = bytes(x[h] for h in s)
        back = {}
        for c,p in enumerate(ac):
            back.setdefault(act(target,inv(p)),[]).append(c)
        after = [act(xs,p) for p in ac]
        totals = {d:0 for d in (21,23)}
        pairs = 0
        for j,p in enumerate(bt):
            seam = mul(mul(up,p),vp)
            for c,z in enumerate(after):
                for d in back.get(act(z,seam),()):
                    pairs += 1
                    for budget in totals:
                        totals[budget] += weight(ah[c],ah[d],j,budget-len(w)-len(u)-len(v))
        rows.append(dict(slice=rid,anchor_cost=len(w),outer_core_pairs=pairs,
                         tuple_upper=totals,fraction_upper={d:min(1,n/full) for d,n in totals.items()}))
    return dict(scope='Fixed seams and the survey anchor for each slice. Counts all '
        'priced triples of checkerboard actions satisfying S0. Other coordinates '
        'and collisions can only reduce distinct coverage.',full_slice=full,seams=[u,v],
        slices=rows,seconds=round(monotonic()-start,3))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
