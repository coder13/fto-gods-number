"""Audit relative translates of the exact depth-nine miss set."""
from array import array
from collections import Counter
from random import Random
from audit_tails import shell, add, neg, turns
from orbit13 import inverse, prod, symmetries

WIDTH = 81
ALL = (1 << WIDTH) - 1
corners = list(shell)
indices = {p: i for i, p in enumerate(corners)}
miss = {p: [e for e in range(WIDTH) if not (shell[p] >> (729+e)) & 1]
        for p in corners if (shell[p] >> 729) & ALL != ALL}
support = list(miss)
diff = [[add[e][neg[f]] for f in range(WIDTH)] for e in range(WIDTH)]


def calculate():
    counts = [array('H', [0]) * WIDTH for p in corners]
    projection = [0] * len(corners)
    for i, (p, edges) in enumerate(miss.items()):
        bit = 1 << i
        for q in support:
            k = indices[prod(p, inverse_by_corner[q])]
            projection[k] |= bit
            c = counts[k]
            for e in edges:
                differences = diff[e]
                for f in miss[q]:
                    d = differences[f]
                    c[d] += 1
    return counts, projection


inverse_by_corner = {p: inverse(p) for p in corners}


def summarize(counts, projection):
    hist = Counter(x for row in counts for x in row)
    print('relative shifts by intersection size', sorted(hist.items()), flush=True)
    print('corner rows by # edge shifts giving an empty intersection',
          sorted(Counter(row.count(0) for row in counts).items()), flush=True)
    print('corner projections overlap min/max and empty count',
          min(map(int.bit_count, projection)), max(map(int.bit_count, projection)),
          projection.count(0), flush=True)
    max_overlap = max(x for row in counts[1:] for x in row)
    print('max nonidentity corner relative overlap', max_overlap, flush=True)
    assert sum(x*n for x,n in hist.items()) == 2489**2
    distances = Counter()
    disjoint = Counter()
    for p, row in zip(corners, counts):
        reached = shell[p]
        for e, overlap in enumerate(row):
            d = next((d for d in range(11) if reached >> (WIDTH*d+e) & 1), 11)
            distances[d] += 1
            disjoint[d] += overlap == 0
    print('shifts and disjoint by relative group distance',
          [(d, distances[d], disjoint[d]) for d in sorted(distances)], flush=True)
    print('zero counts per edge coordinate, distribution',
          sorted(Counter(sum(row[e] == 0 for row in counts) for e in range(WIDTH)).items()),
          flush=True)
    print('zero counts by edge offset', [sum(row[e] == 0 for row in counts)
                                         for e in range(WIDTH)], flush=True)

    # Conjugation by corner symmetries projects from the full group to corners.
    syms = [(b, inverse(b)) for b in symmetries()]
    orbits = []
    seen = set()
    for p in corners:
        if p in seen:
            continue
        orbit = {prod(b, prod(g, v)) for b,v in syms for g in (p,inverse_by_corner[p])}
        orbits.append(orbit)
        seen.update(orbit)
    print('corner symmetry+inverse orbit count', len(orbits), flush=True)


def canonical_stats(counts, projection):
    identity = corners[0]
    generators = [bytes(turn(identity)) for turn in turns.values()]
    assert len(generators) == 8
    syms = []
    for b in symmetries():
        v = inverse(b)
        images = [generators.index(prod(b, prod(g, v))) for g in generators[:4]]
        emap = [0]*WIDTH
        for e in range(WIDTH):
            for k, target in enumerate(images):
                emap[e] += (e // 3**k % 3 * (1 + target//4) % 3)*3**(target%4)
        syms.append((b, v, emap))
        for p in support:
            q = prod(b, prod(p, v))
            assert sorted(emap[e] for e in miss[p]) == miss[q], (p, q, images)
    seen = bytearray(len(corners)*WIDTH)
    reps = []
    for i, p in enumerate(corners):
        for e in range(WIDTH):
            if seen[WIDTH*i+e]:
                continue
            reps.append((i,e))
            for b,v,emap in syms:
                for q,f in ((p,e),(inverse_by_corner[p],neg[e])):
                    j = indices[prod(b, prod(q, v))]
                    assert counts[j][emap[f]] == counts[i][e]
                    seen[WIDTH*j+emap[f]] = 1
    assert all(seen)
    print('full symmetry+inverse orbits', len(reps), 'disjoint reps',
          sum(counts[i][e] == 0 for i,e in reps), 'sum of overlap sizes',
          sum(counts[i][e] for i,e in reps), flush=True)
    seen = set()
    representatives = []
    for i,p in enumerate(corners):
        if p in seen:
            continue
        representatives.append(i)
        seen.update(prod(b, prod(q, v)) for b,v,_ in syms
                    for q in (p,inverse_by_corner[p]))
    print('corner canonical table entries',
          sum(projection[i].bit_count() for i in representatives),
          'summed full overlap', sum(sum(counts[i]) for i in representatives), flush=True)


def triples(counts, projection, samples=100000):
    rand = Random(20261230)
    projected_hist = Counter()
    pair_success = [0,0,0]
    projected_pair_success = 0
    triple_stats = Counter()
    best_hist = Counter()
    for _ in range(samples):
        i = rand.randrange(len(corners))
        j = rand.randrange(len(corners))
        e = rand.randrange(WIDTH)
        f = rand.randrange(WIDTH)
        p, q = corners[i], corners[j]
        k = indices[prod(inverse_by_corner[p], q)]
        projected = projection[i] & projection[j]
        projected_hist[projected.bit_count()] += 1
        projected_pair_success += 0 in (projection[i], projection[j], projection[k])
        sizes = [counts[i][e], counts[j][f], counts[k][diff[f][e]]]
        best_hist[min(sizes)] += 1
        pair = [size == 0 for size in sizes]
        for h in range(3): pair_success[h] += pair[h]
        triple_stats['one pair disjoint'] += any(pair)
        if any(pair):
            continue
        p_inv, q_inv = inverse_by_corner[p], inverse_by_corner[q]
        by_precision = [True] * 5
        while projected:
            bit = projected & -projected
            projected ^= bit
            corner = support[bit.bit_length()-1]
            a,b,c = miss[corner], miss[prod(p_inv,corner)], miss[prod(q_inv,corner)]
            for n, total in enumerate((1,3,9,27,81)):
                if by_precision[n]:
                    xa, xb, xc = (
                        {d % total for d in a},
                        {add[e][d] % total for d in b},
                        {add[f][d] % total for d in c})
                    by_precision[n] = not (xa & xb & xc)
        for n, works in enumerate(by_precision):
            triple_stats[f'triple precision {n} disjoint'] += works
    print('triples samples', samples, 'projected size 0/mean/max',
          projected_hist[0], sum(k*v for k,v in projected_hist.items())/samples, max(projected_hist),
          'projection with a disjoint pair', projected_pair_success,
          'best pair sizes for 0–10', [best_hist[k] for k in range(11)],
          'best pair size max', max(best_hist), 'best pair size mean',
          sum(k*v for k,v in best_hist.items())/samples,
          'individual pair successes', pair_success, 'triple results', dict(triple_stats), flush=True)


def native_triples(counts, projection):
    from itertools import combinations
    from pathlib import Path
    from struct import iter_unpack
    from audit_tails import coordinate, unpack

    data = Path(__file__).resolve().parents[1] / 'data/upper/tails-13-1-11.bin'
    payload = data.read_bytes()

    def records():
        for ring, key, a, w, _, _ in iter_unpack('<B12sQQBI', payload):
            if len(unpack(w)) == 13:
                yield (ring, key), a

    frequencies = Counter(key for key, a in records())
    groups = {key: [] for key, count in frequencies.items() if count >= 2}
    del frequencies
    for key, a in records():
        if key in groups:
            groups[key].append(a)
    results = Counter()
    def difference(u, v):
        p, e = u
        q, f = v
        return indices[prod(inverse_by_corner[p], q)], diff[f][e]

    for words in groups.values():
        coords = list(dict.fromkeys(coordinate(w) for w in words))
        if len(coords) < 2:
            continue
        pairs = {(i, j): difference(u, v)
                 for (i, u), (j, v) in combinations(enumerate(coords), 2)}
        has_pair = any(counts[k][e] == 0 for k, e in pairs.values())
        results['keys with at least two 13 anchors'] += 1
        results['keys with a disjoint 13 pair'] += has_pair
        if len(coords) < 3:
            continue
        results['keys with at least three 13 anchors'] += 1
        results['keys with at least three 13 anchors and a disjoint pair'] += has_pair
        exact = has_pair
        for a,b,c in combinations(range(len(coords)), 3):
            if exact:
                break
            i,e = pairs[a,b]
            j,f = pairs[a,c]
            ip, jp = inverse_by_corner[corners[i]], inverse_by_corner[corners[j]]
            projected = projection[i] & projection[j]
            while projected:
                bit = projected & -projected
                projected ^= bit
                corner = support[bit.bit_length()-1]
                if (set(miss[corner]) & {add[e][d] for d in miss[prod(ip,corner)]} &
                        {add[f][d] for d in miss[prod(jp,corner)]}):
                    break
            else:
                exact = True
        results['keys with at least three 13 anchors and a disjoint triple'] += exact
    print('native improvement-log results', dict(results), flush=True)


if __name__ == '__main__':
    counts, projection = calculate()
    import sys
    if '--native' in sys.argv:
        native_triples(counts, projection)
    else:
        summarize(counts, projection)
        canonical_stats(counts, projection)
        triples(counts, projection)
