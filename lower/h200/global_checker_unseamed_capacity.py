"""Optimistic costed capacity of x H_A H_B H_A in one named center slice.

Only the first center palette is constrained. Every other projection and all
collisions are ignored. Each run is charged its shortest labelled action.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import inv, proj
from global_checker_route import A, B, End
from global_checker_unseamed_three_run import act, Unseamed
from family_wave_dual import check
from model import frames, play, undo

FULL = 1019744590233600000


def main():
    start = monotonic()
    a,b = End(A),End(B)
    ac = [proj(p,S[0]) for p in a.core]
    ai = [inv(p) for p in ac]
    bt = [proj(p,S[0]) for p in b.trit]
    ah = [tuple(Counter(a.depth[81*c+i] for i in range(81))[d] for d in range(12))
          for c in range(11520)]
    # The middle core fixes S0, but its price can depend on its trit.
    bh = []
    for j in range(81):
        h = Counter(b.depth[81*c+j] for c in range(11520))
        bh.append(tuple(sum(n for d,n in h.items() if d<=k) for k in range(12)))

    @lru_cache(100000)
    def convolution(h,g):
        out = [0]*23
        for i,n in enumerate(h):
            for j,m in enumerate(g):
                out[i+j] += n*m
        return tuple(out)

    @lru_cache(200000)
    def price(h,g,j,budget):
        if budget<0: return 0
        return sum(n*bh[j][min(11,budget-d)] for d,n in enumerate(convolution(h,g))
                   if n and d<=budget)

    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    survey = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices']
    rows = []
    for rid,(target,r) in enumerate(zip(targets,survey,strict=True)):
        w = tuple(int(c,16) for c in r['anchor_word'])
        x = play(frames[r['anchor_frame']],w)
        xs = bytes(x[h] for h in S[0])
        back = defaultdict(list)
        for d,p in enumerate(ai):
            back[act(target,p)].append(d)
        totals = {21:0,23:0}
        pairs = 0
        for j,p in enumerate(bt):
            for c,q in enumerate(ac):
                for d in back.get(act(act(xs,q),p),()):
                    pairs += 1
                    for budget in totals:
                        totals[budget] += price(ah[c],ah[d],j,budget-len(w))
        rows.append(dict(slice=rid,anchor_cost=len(w),center_core_pairs=pairs,
            tuple_upper=totals, fraction_upper={k:min(1,n/FULL) for k,n in totals.items()}))
    return dict(full_slice=FULL,slices=rows,seconds=round(monotonic()-start,3),
        scope='One survey anchor per named slice, all A-B-A actions. Only S0 and '
        'additive shortest-action prices are constrained. Other coordinates and '
        'collisions can only reduce coverage. This does not bound unions of anchors.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
