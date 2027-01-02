"""Capacity of the fixed <=13-entry, one-checkerboard continuation scheme."""
import argparse
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
import json
from math import factorial

from model import (allow, frames, group_actions, identity, moves, require,
                   rotations, solved, step)
from global_checker_corner_audit import A, B, B_TO_A, P

SIDE_A = frozenset(m % 8 for m in A)
SIDE_B = frozenset(m % 8 for m in B)


def invert(p):
    return bytes(p.index(i) for i in identity)


def conjugate(p):
    q = invert(p)
    return [moves.index(step(q, step(m, p))) for m in moves]


def projection_group(gens, lo, hi):
    start = bytes(range(hi-lo))
    pad = bytes(256-(hi-lo))
    local = [bytes(i-lo for i in moves[m][lo:hi]) for m in gens]
    states, seen = [start], {start}
    for p in states:
        table = p + pad
        for m in local:
            q = m.translate(table)
            if q not in seen:
                seen.add(q)
                states.append(q)
    return states, seen


def normal_counts(depth):
    counts = [1]
    layer = {m: 1 for m in range(16)}
    if depth:
        counts.append(16)
    for d in range(2, depth+1):
        nxt = Counter()
        for last, n in layer.items():
            for m in range(16):
                if allow[16*last+m]:
                    nxt[m] += n
        layer = nxt
        counts.append(sum(layer.values()))
    check = [1, 16, 208]
    for _ in range(3, depth+1):
        check.append(12*(check[-1]+check[-2]))
    require(counts == check[:depth+1], 'normal recurrence')
    return counts


def run(full):
    require(SIDE_A.isdisjoint(SIDE_B) and len(SIDE_A | SIDE_B)==8, 'sides')
    require(step(P, P)==identity, 'bridge involution')
    require(all(moves.index(step(P, step(moves[b], P)))==a
                for b,a in B_TO_A.items()), 'side conjugation')
    for m in moves:
        require(step(m,moves[moves.index(m)^8])==identity and
                step(m,step(m,m))==identity, 'turn order')
    for a in range(16):
        for b in range(16):
            expected = a%8 != b%8 and (a%8 < b%8 or
                        step(moves[a],moves[b]) != step(moves[b],moves[a]))
            require(bool(allow[16*a+b])==expected, 'normal grammar')
    for r in rotations:
        c = conjugate(r)
        require({c[m]%8 for m in A}==SIDE_A and
                {c[m]%8 for m in B}==SIDE_B, 'rotation preserves sides')
    sides = Counter()
    for p,c in group_actions():
        z = conjugate(p)
        a, b = {z[m]%8 for m in A}, {z[m]%8 for m in B}
        require((a,b) in ((SIDE_A,SIDE_B),(SIDE_B,SIDE_A)), 'symmetry sides')
        require(all(step(c,step(f,p)) in frames for f in frames), 'frame action')
        sides['preserve' if a==SIDE_A else 'exchange'] += 1
    require(sides=={'preserve':288,'exchange':288}, 'symmetry counts')
    for label, gens in [('A',A),('B',B)]:
        edges, edge_set = projection_group(gens,24,36)
        require(len(edges)==81, 'edge projection')
        require([j for j,r in enumerate(rotations)
                 if r[24:36] in {bytes(24+i for i in e) for e in edges}]==[0],
                'rotation intersection')
        corners, corner_set = projection_group(gens,0,24)
        require(len(corners)==11520, 'corner projection')
        require(len({bytes(solved[i] for i in p) for p in corners})==11520,
                'corner action must be free on solved colours')
        require(all(m[:24] in corner_set for m in moves), 'all legal corners in orbit')
    if full:
        # Independent full-site BFS also checks that centres introduce no
        # extra kernel beyond the corner and edge projections.
        from global_checker_mixed_offsets import group
        perms, _, _, _, _ = group()
        require(len(perms)==933120, 'full B subgroup')
    # The conjugation by P transfers the full subgroup order from B to A.
    counts = normal_counts(13)
    prefixes = sum(counts)
    positions = (factorial(12)//2//12) * (factorial(12)//factorial(3)**4)**2 * 11520
    require(positions==31408133379194880000000, 'position census')
    group_size = 81*11520
    one = prefixes*group_size
    two = 2*one
    with localcontext() as ctx:
        ctx.prec=30
        pct=lambda n: str(Decimal(100*n)/Decimal(positions))
        return dict(normal_by_depth=counts, prefixes=prefixes,
                    positions_mod_rotations=positions, subgroup_order=group_size,
                    symmetry_actions=dict(sides), rotations_preserve=12,
                    single_entry_both_sides_cap=two,
                    single_entry_percent=pct(two),
                    two_entry_both_sides_cap=one,
                    two_entry_percent=pct(one),
                    two_entry_fraction=str(Fraction(one,positions)),
                    full_site_bfs=full)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--full-subgroup',action='store_true',
                   help='also enumerate all 933120 full-site B permutations')
    a=p.parse_args()
    print(json.dumps(run(a.full_subgroup),indent=2))


if __name__=='__main__':
    main()
