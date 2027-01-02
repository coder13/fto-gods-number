"""Audit the index-12 Schreier actions and the cost of frame normalization.

All permutations use the native 60-site model. No position coverage is
credited by this experiment.
"""
from collections import Counter
import argparse
import json

from global_checker_face_transversal import (
    certify, identity, inv, member, moves, mul, require, rotations, solved, volume,
)


def palette_generators():
    """Generate the even colour stabilizer in each of the two centre orbits."""
    out = []
    for side in ((0, 1, 2, 5), (3, 4, 6, 7)):
        sites = [36 + 3*f + j for f in side for j in range(3)]
        groups = [[i for i in sites if solved[i] == c]
                  for c in sorted({solved[i] for i in sites})]
        require(len(groups) == 4 and all(len(g) == 3 for g in groups),
                "colour triples")
        for g in groups:
            p = bytearray(identity)
            for a, b in zip(g, g[1:] + g[:1]):
                p[a] = b
            out.append(bytes(p))
        for g in groups[1:]:
            p = bytearray(identity)
            for a, b in (groups[0][:2], g[:2]):
                p[a], p[b] = b, a
            out.append(bytes(p))
    return out


def ball(gens, radius, start=identity):
    seen = {start: 0}
    frontier = {start}
    for depth in range(1, radius + 1):
        frontier = {mul(p, g) for p in frontier for g in gens} - seen.keys()
        seen.update(dict.fromkeys(frontier, depth))
    return seen


def distance_through(p, gens, forward, radius):
    """Exact distance if ≤2*radius; otherwise None. Generators are inverse closed."""
    if p in forward:
        return forward[p]
    seen, frontier = {p}, {p}
    for d in range(1, radius + 1):
        frontier = {mul(q, g) for q in frontier for g in gens} - seen
        seen.update(frontier)
        hits = [d + forward[q] for q in frontier if q in forward]
        if hits:
            # Later layers can have a smaller total only if a shorter
            # intersection was already present in the forward ball.
            return min(hits)
    return None


def normalized_generators(tables):
    """One turn followed by the unique rotation restoring the tracked edge."""
    generators, frames = [], []
    for m in moves:
        hits = [(r, mul(m, q)) for r, q in enumerate(rotations)
                if member(mul(m, q), tables)]
        require(len(hits) == 1, "normalizing frame")
        r, h = hits[0]
        frames.append(r)
        generators.append(h)
    require(len(set(generators)) == 16, "distinct normalized generators")
    require(all(inv(h) == generators[i ^ 8] for i, h in enumerate(generators)),
            "normalized inverses")
    require(all(mul(mul(h,h),h) == identity for h in generators),
            "normalized order three")
    for r in rotations:
        row = []
        for m in moves:
            hits = [mul(mul(r,m),q) for q in rotations
                    if member(mul(mul(r,m),q), tables)]
            require(len(hits) == 1, "normalized transition")
            row.append(hits[0])
        require(set(row) == set(generators), "frame-independent generators")
    require(all((mul(generators[i],generators[j]) == mul(generators[j],generators[i]))
                == (mul(moves[i],moves[j]) == mul(moves[j],moves[i]))
                for i in range(16) for j in range(16)), "commutation")
    return generators, frames


def normalized_balls(gens, depth):
    """Exact labelled and coloured ball sizes, with multiplicity discarded."""
    seen, frontier = {identity}, {identity}
    colours, colour_frontier = {solved}, {solved}
    sizes = [(1,1)]
    for _ in range(depth):
        frontier = {mul(p,g) for p in frontier for g in gens} - seen
        seen.update(frontier)
        colour_frontier = {mul(p,g) for p in colour_frontier for g in gens} - colours
        colours.update(colour_frontier)
        sizes.append((len(seen),len(colours)))
    return sizes


def compare_physical(gens, edge, depth):
    """Independently normalize physical states and compare complete small balls."""
    def normalize(s):
        hits = [mul(s,r) for r in rotations if s[r[edge]] == solved[edge]]
        require(len(hits) == 1, "unique home edge")
        return hits[0]
    physical, normalized = {solved}, {solved}
    pfront, nfront = {solved}, {solved}
    for _ in range(depth):
        pfront = {normalize(mul(s,m)) for s in pfront for m in moves} - physical
        nfront = {mul(s,g) for s in nfront for g in gens} - normalized
        physical.update(pfront)
        normalized.update(nfront)
        require(physical == normalized, "physical/normalized ball equality")


def excursions(depth=6):
    """Test short first returns to the mask-95 edge stabilizer.

    Enumerate locally normal physical scrambles. A replacement is accepted
    only when its full labelled permutation occurs in the face-only ball.
    """
    from model import allow
    mask, edge = 95, 30
    gens = [m for i,m in enumerate(moves) if mask >> (i % 8) & 1]
    home = ball(gens, depth)
    counts = [Counter() for _ in range(depth+1)]
    actions = [set() for _ in range(depth+1)]

    def visit(p, last, length):
        if length == depth:
            return
        for i,m in enumerate(moves):
            if last >= 0 and not allow[16*last+i]:
                continue
            if length == 0 and m[edge] == edge:
                continue
            q, n = mul(p,m), length+1
            if q[edge] == edge:
                counts[n]["returns"] += 1
                counts[n]["replace"] += int(q in home and home[q] <= n)
                counts[n]["shorten"] += int(q in home and home[q] < n)
                actions[n].add(q)
            else:
                visit(q,i,n)

    visit(identity,-1,0)
    return dict(mask=mask, edge=edge, face_ball=len(home),
                by_length=[dict(counts=c, distinct_actions=len(a))
                           for c,a in zip(counts,actions)])


def audit(mask, depth):
    order, tables, checks = certify([moves[i] for i in range(8) if mask >> i & 1])
    gens = [m for i, m in enumerate(moves) if mask >> (i % 8) & 1]
    require(all(inv(g) in gens for g in gens), "inverse-closed generators")
    require(all(member(k, tables) and all(solved[k[i]] == solved[i]
                for i in range(60)) for k in palette_generators()),
            "colour stabilizer generators")
    # Right cosets H r. Distinctness and completeness follow from the
    # separately certified index 12 and the rotation transversal.
    require(all(not member(mul(inv(a), b), tables)
                for i, a in enumerate(rotations) for b in rotations[i+1:]),
            "distinct transversal")
    transitions = []
    corrections = []
    for r in rotations:
        row, corrections_row = [], []
        for m in moves:
            matches = [(j, mul(mul(r, m), inv(q)))
                       for j, q in enumerate(rotations)
                       if member(mul(mul(r, m), inv(q)), tables)]
            require(len(matches) == 1, "unique coset transition")
            j, h = matches[0]
            require(mul(h, rotations[j]) == mul(r, m), "factorization")
            row.append(j)
            corrections_row.append(h)
        transitions.append(row)
        corrections.append(corrections_row)
    require(all(transitions[transitions[i][m]][m ^ 8] == i
                for i in range(12) for m in range(16)), "inverse transitions")
    inside = [i for i in range(16) if mask >> (i % 8) & 1]

    def orbit(start):
        dist, queue = {start: 0}, [start]
        for x in queue:
            for m in inside:
                y = transitions[x][m]
                if y not in dist:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        return dist

    require(set(orbit(0)) == {0}, "root fixed by H")
    require(len(orbit(1)) == 11 and 0 not in orbit(1), "rank-two action")
    exits = {}
    for m in range(8):
        if m in inside:
            continue
        start = transitions[0][m]
        if start:
            d = orbit(start)
            require(set(d) == set(range(1, 12)), "double coset")
            exits[str(m)] = max(d.values())
    require(exits, "outside representative")
    forward = ball(gens, 5)
    targets = {h for row in corrections for h in row}
    distances = {h: distance_through(h, gens, forward, 5) for h in targets}
    histogram = Counter("gt10" if distances[h] is None else str(distances[h])
                        for row in corrections for h in row)
    distinct = Counter("gt10" if d is None else str(d) for d in distances.values())
    normalized, frames = normalized_generators(tables)
    colour_forward = ball(gens, 5, solved)
    colour_distances = [distance_through(mul(solved,h), gens, colour_forward, 5)
                        for h in normalized]
    colour_histogram = Counter("gt10" if d is None else str(d) for d in colour_distances)
    edge = {61: 28, 95: 30}[mask]
    compare_physical(normalized, edge, min(depth, 3))
    balls = normalized_balls(normalized, depth)
    return dict(order=order, schreier_checks=checks, transitions=transitions,
                root_orbits=[1, 11], outside_to_H_diameter=exits,
                stabilizer_generators=len(palette_generators()),
                radius5_ball=len(forward), distinct_corrections=dict(distinct),
                transition_correction_lengths=dict(histogram),
                normalized_generator_colour_distances=dict(colour_histogram),
                normalized_frames=frames, normalized_balls=balls,
                local_normal_words=[sum(volume(255,d)) for d in range(depth+1)],
                physical_comparison_depth=min(depth,3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=5, choices=range(6))
    parser.add_argument("--excursions", action="store_true",
                        help="count first returns through six turns instead")
    args = parser.parse_args()
    result = excursions() if args.excursions else {str(m): audit(m,args.depth) for m in (61,95)}
    print(json.dumps(result, indent=2))
