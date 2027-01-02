"""Count whole-axis joins for the shared 1089/1090 half quotient.

The default check anchors the six consecutive fixed-corner rows to the
archived 1086..1088 witnesses. Pass --queue to regenerate the full queue.
The result counts tasks only. No distance conclusion or search timing follows.
"""
import argparse
from body_census import fixed_edges
from fixed_rows import fixed
from inverse_six_test import conjugate
from model import identity, moves, require, step
from order_six import ROOT, audit, targets
from six_group_scan import G, K, census, half, inv, kmap, perm
from six_supergroup import D, validate

CASES = {
    1089: bytes.fromhex('010702040503000604020600070103050207050601040003'
                        '181920221c1d21231f1b1e1a2525252626262929292b2b2b2727272424242828282a2a2a'),
    1090: bytes.fromhex('020401070006050306000402030507010506020700030104'
                        '181920221c1d21231f1b1e1a2525252626262929292b2b2b2727272424242828282a2a2a'),
}

def bind(full):
    x = CASES[1089]
    require(step(x, D) == CASES[1090], 'global flip')
    body = x[24:]
    stabilizer = [(p,c) for p,c in G if step(c, step(x, p[24:])) == body]
    require(len(stabilizer) == 6, 'body stabilizer')
    corners = sorted(frozenset.intersection(*(fixed(g) for g in stabilizer)))
    require(len(corners) == 6, 'fixed-corner count')
    # Queue order sorts by score, body and then corner. This body is contiguous.
    local = [None]*1086 + [c+body for c in corners]
    path = ROOT/'six-samples/sample1080/words.tsv'
    archived = [s for s in path.read_text().splitlines() if int(s.split()[0]) in range(1086,1089)]
    require(set(audit(local, archived)) == {1086,1087,1088}, 'queue anchors')
    require(all(local[i] == t for i,t in CASES.items()), 'local case binding')
    if full:
        q = targets()
        require(q[1086:1092] == local[1086:], 'full queue binding')

def groups(t):
    validate(t)
    a = perm(t)
    L,k,H,left,right = half(a)
    require(len(H) == 48 and H == left == right and inv(a) in L, 'reversible half')
    require({inv(x) for x in L} == L, 'inverse closure')
    require((census(k,H), census(k,L)) == (208740,720), 'edge classes or fixed classes')
    return k,H,L

def counts(k,H,L):
    axes = [(a,b) for a in range(8) for b in range(a+1,8)
            if step(moves[a],moves[b]) == step(moves[b],moves[a])]
    require(len(axes) == 4 and sorted(sum(axes,())) == list(range(8)), 'opposite pairs')
    totals = [0,0]
    # On (edge, chosen axis), shift within C3 x C3, apply K0 and
    # relabel by H or L. Only actions preserving the axis contribute
    # fixed points. Averaging the L coset counts translation-fixed
    # H-orbits because each invariant orbit contributes its size
    # times its stabilizer order.
    for p,c in K:
        if kmap(p,c) not in k:
            continue
        colors = [[identity[:24] + bytes(h[c[j]] for j in range(24,36)) + identity[36:]
                   for h in group] for group in (H,L)]
        for a,b in axes:
            if conjugate(p)[a] % 8 not in (a,b):
                continue
            for u in (identity,moves[a],moves[a+8]):
                for v in (identity,moves[b],moves[b+8]):
                    site = step(step(u,v),p)
                    for j,rows in enumerate(colors):
                        totals[j] += sum(fixed_edges(site,y) for y in rows)
    order = 9*len(k)*len(H)
    require(order == 10368 and all(x % order == 0 for x in totals), 'Burnside denominator')
    ordinary,loops = (x//order for x in totals)
    require((ordinary,loops) == (92656,0), 'axis orbit count')
    tasks = (ordinary+loops)//2
    # Sum of reciprocal stabilizer orders. Each non-free orbit
    # contributes at least one half to the excess over this mass.
    mass,remainder = divmod(4*239500800,2*order)
    require((tasks,mass,remainder) == (46328,46200,0), 'task mass')
    print('axis classes', ordinary, 'translation-fixed', loops, 'paired tasks', tasks)
    print('mass', mass, 'non-free tasks at most', 2*(tasks-mass))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--queue', action='store_true')
    bind(parser.parse_args().queue)
    k,H,L = groups(CASES[1089])
    k2,H2,L2 = groups(CASES[1090])
    require(k == k2 and H == H2 and {x[24:] for x in L} == {x[24:] for x in L2},
            'different quotient or body translations')
    print('1089/1090 edge classes', census(k,H), 'translation-fixed', census(k,L))
    counts(k,H,L)
