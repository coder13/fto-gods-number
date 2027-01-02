"""Check index-12 face subgroups and bound their 23-turn word volumes.

The deterministic Schreier-chain construction adapts the project's Pi
research in face_subgroups.py. A separate pass verifies generator recipes
and all Schreier generators, using only the native move tables.
"""
import argparse
from collections import defaultdict
from itertools import permutations, product
import json
from math import factorial, prod

from model import allow, identity, moves, parity, require, rotations, solved
from global_checker_fixed13_ceiling import projection_group

PAD = bytes(196)


def mul(a, b):
    return b.translate(a + PAD)


def inv(p):
    q = bytearray(60)
    for i, j in enumerate(p):
        q[j] = i
    return bytes(q)


def level(p):
    return next((i for i, x in enumerate(p) if i != x), 60)


def evaluate(word, gens):
    p = identity
    for i in word:
        p = mul(p, gens[i-1] if i > 0 else inv(gens[-i-1]))
    return p


def inverse_word(w):
    return tuple(-x for x in reversed(w))


def build_transversals(gens):
    levels = [level(g) for g in gens]
    tables = []
    for b in range(60):
        active = [(i, g) for i, g in enumerate(gens) if levels[i] >= b]
        orbit = {b: (identity, identity, ())}
        queue = [b]
        for x in queue:
            p, _, word = orbit[x]
            for i, g in active:
                y = g[x]
                if y not in orbit:
                    q = mul(g, p)
                    orbit[y] = (q, inv(q), (i+1,) + word)
                    queue.append(y)
        tables.append(orbit)
    return tables, levels


def sift(p, tables, start=0, word=()):
    for b in range(start, 60):
        x = p[b]
        if x == b:
            continue
        if x not in tables[b]:
            return p, word, b
        _, q, w = tables[b][x]
        p, word = mul(q, p), inverse_word(w) + word
    require(p == identity, "sift residue")
    return p, word, 60


def chain(original):
    gens = list(original)
    recipes = [None] * len(gens)
    for _ in range(100):
        tables, levels = build_transversals(gens)
        additions = {}
        for b, orbit in enumerate(tables):
            active = [(i, g) for i, g in enumerate(gens) if levels[i] >= b]
            for x, (tx, _, wx) in orbit.items():
                for i, g in active:
                    _, tyi, wy = orbit[g[x]]
                    h = mul(tyi, mul(g, tx))
                    if h == identity:
                        continue
                    word = inverse_word(wy) + (i+1,) + wx
                    p, w, k = sift(h, tables, b+1, word)
                    if k < 60:
                        additions.setdefault((k, p[k]), (p, w))
        if not additions:
            return gens, recipes
        known = set(gens)
        for _, (p, w) in sorted(additions.items()):
            if p not in known:
                known.add(p)
                gens.append(p)
                recipes.append(w)
        require(len(gens) < 2000, "chain size")
    raise ValueError("chain iteration limit")


def certify(original):
    gens, recipes = chain(original)
    for i in range(len(original), len(gens)):
        require(evaluate(recipes[i], gens[:i]) == gens[i], "generator recipe")
    tables, levels = build_transversals(gens)
    require(all(sift(g, tables)[2] == 60 for g in original), "original membership")
    checks = 0
    for b, orbit in enumerate(tables):
        for x, (tx, _, _) in orbit.items():
            for g, l in zip(gens, levels):
                if l < b:
                    continue
                _, tyinv, _ = orbit[g[x]]
                h = mul(tyinv, mul(g, tx))
                require(sift(h, tables, b+1)[2] == 60, "Schreier closure")
                checks += 1
    return prod(map(len, tables)), tables, checks


def volume(mask, depth):
    selected = [m for m in range(16) if mask >> (m % 8) & 1]
    layer = {m: 1 for m in selected}
    counts = [1, len(selected)]
    for _ in range(2, depth+1):
        layer = {m: sum(n for p, n in layer.items() if allow[16*p+m])
                 for m in selected}
        counts.append(sum(layer.values()))
    return counts[:depth+1]


def member(p, tables, start=0):
    # Membership only, without constructing a potentially long word.
    for b in range(start, 60):
        x = p[b]
        if x == b:
            continue
        if x not in tables[b]:
            return False
        p = mul(tables[b][x][1], p)
    return p == identity


def census(full_order, full):
    sides = ((0,1,2,5), (3,4,6,7))
    centres = [tuple(36+3*f+j for f in side for j in range(3)) for side in sides]
    for sites in (tuple(range(24)), tuple(range(24,36)), *centres):
        for m in moves:
            require(sorted(m[i] for i in sites)==sorted(sites), "site orbit")
            require(parity([m[i] for i in sites])==0, "site parity")
    corners, corner_set = projection_group((3,4,6,7), 0, 24)
    require(len(corners)==11520 and all(m[:24] in corner_set for m in moves),
            "corner group")
    require(len({bytes(solved[i] for i in p) for p in corners})==11520,
            "corner colour action is free")

    def colour_stabilizers(sites):
        groups = [[i for i in sites if solved[i]==c] for c in sorted({solved[i] for i in sites})]
        require(len(groups)==4 and all(len(g)==3 for g in groups), "colour triples")
        out = []
        for choices in product(*(permutations(g) for g in groups)):
            p = bytearray(identity)
            for g, q in zip(groups, choices):
                for i, j in zip(g, q):
                    p[i] = j
            if parity([p[i] for i in sites])==0:
                out.append(bytes(p))
        require(len(out)==648, "even colour stabilizer")
        return out
    a,b = (colour_stabilizers(s) for s in centres)
    checked = 0
    for x in a:
        for y in b:
            p = mul(x,y)
            require(all(solved[p[i]]==solved[i] for i in range(60)) and
                    member(p,full,36), "stabilizer membership")
            checked += 1
    # Every solved-colour stabilizer fixes corners and edges, and its
    # centre actions are even within each of the two colour orbits.
    require(checked==419904 and full_order % (checked*12)==0, "orbit divisor")
    count = full_order//(checked*12)
    require(count==31408133379194880000000, "position census")
    return dict(colour_stabilizer=checked, oriented=full_order//checked,
                modulo_rotations=count)


def outside_volume(mask, depth):
    """Cumulative normal scrambles by exact number of turns outside mask."""
    layer = {(m, int(not (mask >> (m % 8) & 1))): 1 for m in range(16)}
    totals = [0] * (depth+1)
    totals[0] = 1
    for d in range(1, depth+1):
        for (_, k), n in layer.items():
            totals[k] += n
        nxt = {}
        for (p, k), n in layer.items():
            for m in range(16):
                if allow[16*p+m]:
                    key = m, k + int(not (mask >> (m % 8) & 1))
                    nxt[key] = nxt.get(key, 0) + n
        layer = nxt
    require(totals[0] == sum(volume(mask, depth)), "inside volume")
    require(sum(totals) == sum(volume(255, depth)), "total volume")
    return totals


def support_volume(depth):
    """Count normal scrambles by exact face support in two ways."""
    layer = {(16, 0): 1}
    counts = [0] * 256
    counts[0] = 1
    for _ in range(depth):
        nxt = defaultdict(int)
        for (last, mask), n in layer.items():
            for m in range(16):
                if last == 16 or allow[16*last+m]:
                    nxt[m, mask | (1 << (m % 8))] += n
        layer = nxt
        for (_, mask), n in layer.items():
            counts[mask] += n
    # A subset Möbius inversion gives the same exact-support counts.
    inverse = [sum(volume(mask, depth)) for mask in range(256)]
    for bit in range(8):
        for mask in range(256):
            if mask >> bit & 1:
                inverse[mask] -= inverse[mask ^ (1 << bit)]
    require(counts == inverse, "support inversion")
    return [sum(n for mask,n in enumerate(counts) if mask.bit_count()==k)
            for k in range(9)]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--census", action="store_true",
                        help="also check all 419,904 colour stabilizers")
    args=parser.parse_args()
    results = {}
    full_order, full, checks = certify([moves[i] for i in range(8)])
    require(full_order == 11520 * 239500800**3, "full group order")
    require(all(sift(r, full)[2] == 60 for r in rotations), "frame membership")
    require(len({r[24:36] for r in rotations})==12, "free frame action")
    require(all(mul(a,b) in rotations for a in rotations for b in rotations),
            "rotation group")
    population = (factorial(12)//2//12) * (factorial(12)//factorial(3)**4)**2 * 11520
    for mask in (61, 95):
        order, tables, n = certify([moves[i] for i in range(8) if mask >> i & 1])
        require(full_order == 12*order, "index")
        require(all(sift(moves[i], tables)[2] == 60 for i in range(8)
                    if mask >> i & 1), "face membership")
        require(all(sift(mul(inv(a), b), tables)[2] != 60
                    for i, a in enumerate(rotations) for b in rotations[i+1:]),
                "rotation transversal")
        counts = volume(mask, 23)
        total = sum(counts)
        require(total < population, "volume obstruction")
        outside = outside_volume(mask, 23)
        minimum = next(k for k in range(24) if sum(outside[:k+1]) >= population)
        results[str(mask)] = dict(faces=[i for i in range(8) if mask >> i & 1],
                                  order=order, index=12, schreier_checks=n,
                                  normal_by_depth=counts, through_23=total,
                                  outside_face_counts=outside,
                                  first_volume_possible_outside_turns=minimum,
                                  population=population)
    support = support_volume(23)
    require(sum(support)==sum(volume(255,23)), "support total")
    result=dict(full_order=full_order, full_schreier_checks=checks, masks=results,
                normal_by_distinct_faces=support)
    if args.census:
        result["census"] = census(full_order,full)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
