"""Costed per-slice capacity for alternating checkerboard routes.

Fix all factors except one whose core acts on the named target palette.
For each trit of that factor at most M core choices can hit the palette.
Use the cheapest M prices for an upper bound at every total budget.
"""
from itertools import combinations
import json
from collections import Counter

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_capacity import convolution
from global_checker_interleaved_fiber import proj
from global_checker_interleaved_projection import partitions
from global_checker_route import A, B, End
from global_checker_cells import HIST
from model import frames, moves


def stabilizer(end, side):
    perms = [proj(p,S[side]) for p in end.core]
    assert len(set(perms))==11520
    assert len({proj(p,S[side]) for p in end.trit})==1
    assert all(proj(p,S[1-side])==bytes(range(12)) for p in end.core)
    triples = list(combinations(range(12),3))
    masks = {t:0 for t in triples}
    for j,p in enumerate(perms):
        bit = 1<<j
        for t in triples:
            if {p[i] for i in t}==set(t):
                masks[t] |= bit
    best, checked = 0, 0
    for x in partitions():
        blocks = [tuple(i for i,c in enumerate(x) if c==j) for j in range(4)]
        mask = (1<<len(perms))-1
        for t in blocks:
            mask &= masks[t]
        best = max(best,mask.bit_count())
        checked += 1
    assert checked==15400 and best==18
    return best


def cheapest_hist(end, cap):
    h = [0]*len(HIST)
    for t in range(81):
        for d in sorted(end.depth[81*c+t] for c in range(11520))[:cap]:
            h[d] += 1
    assert sum(h)==81*cap
    return h


def main():
    ends = [End(A),End(B)]
    for f in frames:
        for sites in S:
            assert sorted(Counter(f[i] for i in sites).values())==[3]*4
    assert all({p[i] for i in sites}==set(sites) for p in moves for sites in S)
    caps = [stabilizer(e,s) for s,e in enumerate(ends)]
    priced = [cheapest_hist(e,m) for e,m in zip(ends,caps)]
    # If both named palettes are fixed, choose one active core on each
    # side. Each fixes the opposite side, so the two constraints are
    # independent after all remaining factors and both trits are fixed.
    pair_rows = []
    q = convolution(priced[0],priced[1],23)
    for r in range(2,7):
        if r>2:
            q = convolution(q,HIST,23)
        q = convolution(q,[1,0,64],23)
        budgets = {}
        for d in (21,23):
            total, bounds = 0, []
            for k in range(7):
                total += 24*16**k*sum(q[:d-k+1])
                bounds.append(str(total))
            pair_pop = 11520*239500800
            budgets[str(d)] = dict(upper_by_max_prefix=bounds,
                first_inconclusive_prefix=next((k for k,n in enumerate(bounds)
                                                if int(n)>=pair_pop),None))
        pair_rows.append(dict(runs=r,budgets=budgets))
    return dict(scope='Upper bound per fixed named center pair with four triples per side, '
        'for alternating checkerboard factors and seams of at most two turns. '
        'Counts tuples with multiplicity; conditional on native group census.',
        stabilizer_caps=caps,active_cheapest_histograms=priced,internal_histogram=HIST,
        named_center_pair_population=str(11520*239500800),
        named_center_pair_results=pair_rows)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
