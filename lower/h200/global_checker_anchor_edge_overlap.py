"""Check whether edge projections separate the three anchor families.

An empty intersection proves full-state disjointness, even before charging
the two internal paths. Nonempty intersections require a full-state check.
"""
from collections import Counter
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import frames, play, solved


def main():
    started = monotonic()
    left,right = End(A),End(B)
    edges = tuple(range(24,36))
    ta = {proj(p,edges) for p in left.trit}
    tb = {proj(p,edges) for p in right.trit}
    cosets,products = set(),set()
    for b in right.moves:
        for a in left.moves:
            u = proj(play(bytes(range(60)),(b,a)),edges)
            coset = frozenset(mul(mul(p,u),q) for p in ta for q in tb)
            if coset in cosets:
                continue
            assert not products & coset
            cosets.add(coset)
            products.update(coset)
    assert len(cosets)==49 and len(products)==49*81**2
    plan = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())
    old = json.loads((ROOT/'results/global-checker-interleaved-fiber.json').read_text())
    old_x = bytes.fromhex(old['anchor']['state'])
    def edge(x):
        p = bytes(v-24 for v in x[24:36])
        assert set(p)==set(range(12))
        return p
    memo = {}
    def intersect(x,y):
        d = mul(inv(edge(x)),edge(y))
        if d not in memo:
            # mul(d,p) acts by translating each entry of p through d.
            table = d+bytes(range(12,256))
            memo[d] = sum(p.translate(table) in products for p in products)
        return memo[d]
    rows = []
    for r in plan['slices']:
        if r['side']!=0:
            continue
        word = [int(m,16) for m in r['anchor_word']]
        x = play(frames[r['anchor_frame']],word)
        rows.append(dict(slice=r['slice'],edge_intersections={
            'solved_short':intersect(solved,x),
            'solved_three':intersect(solved,old_x),
            'short_three':intersect(x,old_x)}))
    return dict(scope='Exact intersections of unpriced edge projections for the '
        '49 retained middle cosets. Zero implies full-state disjointness. '
        'Positive counts do not establish full-state overlap.',
        edge_projection_size=len(products),distinct_relative_edges=len(memo),
        slices=rows,seconds=round(monotonic()-started,3))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
