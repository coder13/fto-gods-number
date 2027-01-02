"""A uniform optimistic bound for all <=2 anchors and three alternating runs.

Only S0 and the shortest run prices are constrained. Center stabilizers are
computed for each actual named target and its required trit preimages.
"""
from collections import Counter
from itertools import product
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import inv, proj
from global_checker_route import A, B, End
from global_checker_unseamed_three_run import act
from model import frames, play


def main():
    started = monotonic()
    a,b = End(A),End(B)
    s = S[0]
    ac = [proj(p,s) for p in a.core]
    bt = [proj(p,s) for p in b.trit]
    ai = [inv(p) for p in bt]
    assert all(proj(p,s)==bytes(range(12)) for p in a.trit+b.core)
    assert max(a.depth)<=11 and max(b.depth)<=11
    anchors = {}
    for f in frames:
        for w in [()]+[(i,) for i in range(16)]+list(product(range(16),repeat=2)):
            x = play(f,w)
            anchors[x] = min(anchors.get(x,3),len(w))
    costs = Counter(anchors.values())
    # Each core has one price for each of its 81 trits.
    max_a = [max(Counter(a.depth[81*c+i] for i in range(81))[d]
                 for c in range(11520)) for d in range(12)]
    all_a = Counter(a.depth)
    bt_price = [Counter(b.depth[81*c+j] for c in range(11520)) for j in range(81)]
    min_a_trit = [min(a.depth[81*c+j] for c in range(11520)) for j in range(81)]

    def conv(x,y):
        z = Counter()
        for i,n in x.items():
            for j,m in y.items(): z[i+j] += n*m
        return z

    # For fixed first action and middle trit, at most stab(target)
    # last A cores solve S0. Each such core's trit histogram is bounded
    # coefficientwise by max_a.
    forward = conv(conv(all_a,Counter(dict(enumerate(max_a)))),Counter(b.depth))
    # Reverse B-A-B. Fix both B trits i,k and A trit j. The A core
    # maps a fixed palette to a fixed preimage, with at most stab(preimage)
    # choices. Each costs at least min_a_trit[j].
    reverse = Counter()
    for i in range(81):
        for k in range(81):
            h = conv(bt_price[i],bt_price[k])
            for j,d in enumerate(min_a_trit):
                for n,v in h.items(): reverse[n+d] += v
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    rows = []
    full = 1019744590233600000
    for rid,target in enumerate(targets):
        # Stabilizer of target, and of each preimage of target after last B trit.
        sf = sum(act(target,p)==target for p in ac)
        sr = max(sum(act(z,p)==z for p in ac) for z in {act(target,p) for p in ai})
        def bound(budget):
            f = sf*sum(n*sum(v for d,v in forward.items() if d<=budget-c)
                       for c,n in costs.items())
            r = sr*sum(n*sum(v for d,v in reverse.items() if d<=budget-c)
                       for c,n in costs.items())
            return f,r
        f21,r21 = bound(21)
        f23,r23 = bound(23)
        rows.append(dict(slice=rid,stabilizer_forward=sf,stabilizer_reverse_max=sr,
            upper21=[f21,r21],upper23=[f23,r23],
            union_fraction_upper23=min(1,(f23+r23)/full)))
    return dict(anchor_cost_counts=dict(sorted(costs.items())),full_slice=full,slices=rows,
        seconds=round(monotonic()-started,3),scope='All distinct framed anchors of cost <=2, '
        'A-B-A and B-A-B. Counts priced tuples satisfying S0 only. The sum is a '
        'union upper bound, not a distinct-state count. Other anchors or route orders are not covered.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
