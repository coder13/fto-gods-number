"""Price an optimistic S0 projection bound for four alternating runs.

No full-state enumeration. Bounds both orders over all <=2-turn anchors.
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


def conv(a,b):
    c = Counter()
    for i,n in a.items():
        for j,m in b.items():
            if i+j<=23: c[i+j] += n*m
    return c


def main():
    t0 = monotonic()
    a,b = End(A),End(B)
    assert max(a.depth)<=11 and max(b.depth)<=11
    s = S[0]
    assert all(proj(p,s)==bytes(range(12)) for p in a.trit+b.core)
    ac = [proj(p,s) for p in a.core]
    bi = [inv(proj(p,s)) for p in b.trit]
    # An A core has 81 possible trits. Maximise each price bin separately.
    core_hist = [Counter(a.depth[81*c+i] for i in range(81)) for c in range(11520)]
    max_a = Counter({d:max(h[d] for h in core_hist) for d in range(12)})
    ah,bh = Counter(a.depth),Counter(b.depth)
    bt_hist = [Counter(b.depth[81*c+i] for c in range(11520)) for i in range(81)]
    # Price distributions prior to the target-specific stabilizer factor.
    common = conv(conv(ah,bh),max_a)
    by_last_trit = [conv(common,h) for h in bt_hist]
    anchors = {}
    for f in frames:
        for w in [()]+[(i,) for i in range(16)]+list(product(range(16),repeat=2)):
            x = play(f,w)
            anchors[x] = min(anchors.get(x,3),len(w))
    anchor_costs = Counter(anchors.values())
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    full = 1019744590233600000
    rows = []
    for rid,target in enumerate(targets):
        sf = sum(act(target,p)==target for p in ac)
        # In ABAB the final B trit can change the required S0 preimage.
        stabs = [sum(act(z,p)==z for p in ac) for z in (act(target,p) for p in bi)]
        def bounds(budget):
            def priced(h):
                return sum(n*sum(v for d,v in h.items() if d<=budget-c)
                           for c,n in anchor_costs.items())
            forward = sum(stabs[i]*priced(by_last_trit[i]) for i in range(81))
            reverse = sf*priced(conv(common,bh))
            return forward,reverse
        f21,r21 = bounds(21)
        f23,r23 = bounds(23)
        rows.append(dict(slice=rid,stabilizer=sf,preimage_stabilizer_range=[min(stabs),max(stabs)],
            upper21=[f21,r21],upper23=[f23,r23],
            union_fraction_upper23=min(1,(f23+r23)/full)))
    return dict(full_slice=full,anchor_cost_counts=dict(sorted(anchor_costs.items())),slices=rows,
        seconds=round(monotonic()-t0,3),scope='All <=2-turn framed anchors, ABAB and BABA. '
        'S0 and additive prices only. Tuple counts overestimate the union; other '
        'coordinates and collisions can only lower coverage.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
