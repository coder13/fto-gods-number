"""Independent projected BFS and price-bound audit.

The BFS uses only physical corner and edge move permutations. It checks every
native End price, including the distance-11 bin, then recomputes the two
three-run bounds from these independently obtained distances.
"""
from array import array
from collections import Counter, defaultdict
from functools import lru_cache
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_route import A, B, End
from model import frames, moves, play


def direct_prices(faces):
    gens = [moves[m] for f in faces for m in (f,f+8)]

    def projected(lo,hi):
        sites = list(range(lo,hi))
        perms,ids,arcs = [bytes(range(hi-lo))],{bytes(range(hi-lo)):0},[]
        for p in perms:
            row = []
            for m in gens:
                q = bytes(p[m[h]-lo] for h in sites)
                if q not in ids:
                    ids[q] = len(perms)
                    perms.append(q)
                row.append(ids[q])
            arcs.append(row)
        return perms,ids,arcs

    cs,ci,ca = projected(0,24)
    es,ei,ea = projected(24,36)
    assert len(cs)==11520 and len(es)==81
    n = len(es)
    dist = bytearray([255])*(len(cs)*n)
    dist[0] = 0
    queue = array('I',[0])
    for z in queue:
        c,e = divmod(z,n)
        for cc,ee in zip(ca[c],ea[e]):
            v = cc*n+ee
            if dist[v]==255:
                dist[v] = dist[z]+1
                queue.append(v)
    assert len(queue)==len(dist) and max(dist)==11
    return ci,ei,dist


def main():
    t0 = monotonic()
    ends = [End(A),End(B)]
    prices = []
    for faces,end in zip((A,B),ends):
        ci,ei,dist = direct_prices(faces)
        grid = []
        for c,p in enumerate(end.core):
            row = []
            for j,q in enumerate(end.trit):
                d = dist[81*ci[p[:24]]+ei[bytes(h-24 for h in q[24:36])]]
                assert d==end.depth[81*c+j]
                row.append(d)
            grid.append(row)
        prices.append(grid)
    a,b = prices
    ha = Counter(d for row in a for d in row)
    hb = Counter(d for row in b for d in row)
    ah = [Counter(row) for row in a]
    bh = [Counter(row[j] for row in b) for j in range(81)]
    maxa = Counter({d:max(h[d] for h in ah) for d in range(12)})
    mina = [min(row[j] for row in a) for j in range(81)]

    def conv(x,y):
        z = Counter()
        for d,n in x.items():
            for e,m in y.items():
                z[d+e] += n*m
        return z

    @lru_cache(None)
    def cum(items,cap):
        return sum(n for d,n in items if d<=cap)

    def below(h,cap):
        return cum(tuple(sorted(h.items())),cap)

    def action(x,p):
        return bytes(x[h] for h in p)

    def proj(p,sites):
        pos = {s:i for i,s in enumerate(sites)}
        return bytes(pos[p[s]] for s in sites)

    ac = [proj(p,S[0]) for p in ends[0].core]
    bt = [proj(p,S[0]) for p in ends[1].trit]
    bi = [bytes(p.index(i) for i in range(12)) for p in bt]
    anchors = {}
    for f in frames:
        for word in [()]+[(i,) for i in range(16)]+[(i,j) for i in range(16) for j in range(16)]:
            x = play(f,word)
            anchors[x] = min(anchors.get(x,3),len(word))
    counts = Counter(anchors.values())
    expected = json.loads((ROOT/'results/global-checker-all-short-anchors-bound.json').read_text())
    fixed = json.loads((ROOT/'results/global-checker-unseamed-capacity.json').read_text())
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    survey = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices']
    fwd = conv(conv(ha,hb),maxa)
    rev = Counter()
    for i in range(81):
        for k in range(81):
            pair = conv(bh[i],bh[k])
            for d in mina:
                for p,n in pair.items(): rev[p+d] += n
    for rid,target in enumerate(targets):
        stab = sum(action(target,p)==target for p in ac)
        pre_stabs = []
        for q in bi:
            pre = action(target,q)
            pre_stabs.append(sum(action(pre,p)==pre for p in ac))
        for budget in (21,23):
            f = stab*sum(n*below(fwd,budget-cost) for cost,n in counts.items())
            r = max(pre_stabs)*sum(n*below(rev,budget-cost) for cost,n in counts.items())
            assert [f,r]==expected['slices'][rid]['upper'+str(budget)]
        # Fixed-anchor forward bound, using direct histogram prices.
        row = survey[rid]
        w = tuple(int(c,16) for c in row['anchor_word'])
        x = play(frames[row['anchor_frame']],w)
        xs = bytes(x[h] for h in S[0])
        back = defaultdict(list)
        for d,p in enumerate(ac):
            pi = bytes(p.index(i) for i in range(12))
            back[action(target,pi)].append(d)
        totals = {21:0,23:0}
        for j,p in enumerate(bt):
            for c,q in enumerate(ac):
                for d in back.get(action(action(xs,q),p),()):
                    hist = conv(conv(ah[c],ah[d]),bh[j])
                    for budget in totals:
                        totals[budget] += below(hist,budget-len(w))
        for budget in totals:
            assert totals[budget]==fixed['slices'][rid]['tuple_upper'][str(budget)]
    return dict(physical_bfs_actions=2*933120,price_bins=list(range(12)),
        slices_checked=len(targets),bounds_checked=4*len(targets),
        seconds=round(monotonic()-t0,3),scope='Independent physical projection BFS '
        'and alternate price convolution. Checks corrected three-run bounds only.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
