"""Light physical-coordinate control for the row-mask union.

Default checks use radius-two balls. --full additionally audits the
933120-coordinate subgroup distance table, with no full-state search.
"""
from array import array
from collections import Counter
from hashlib import sha256
from random import Random
import sys
from global_checker_multi_arrival_masks import translate, union_masks
from global_checker_route import B, factor
from model import identity, moves, solved, step


def main():
    generators = [m for f in B for m in (f, f+8)]
    support = set(range(24, 36)) | {36+3*f+j for f in B for j in range(3)}
    core, arcs = factor(generators, set(identity)-support)
    ids = {p: i for i, p in enumerate(core)}
    inv = [bytes(p.index(i) for i in identity) for p in core]
    assert len(ids) == 11520
    tg = [bytes(moves[f][i] if i in support else i for i in identity) for f in B]
    trits = []
    for t in range(81):
        p = identity
        for w, g in zip((1, 3, 9, 27), tg):
            for _ in range(t//w % 3):
                p = step(p, g)
        trits.append(p)
    ti = {p: i for i, p in enumerate(trits)}
    assert len(ti) == 81
    assert len({step(solved, p)[:24] for p in core}) == 11520
    assert len({p[24:36] for p in trits}) == 81
    # Verify the base-3 convention used by the bit masks against actual
    # physical permutations, including carries modulo 3 in each digit.
    def add(a, b):
        return sum(((a//w + b//w) % 3)*w for w in (1, 3, 9, 27))
    for a in range(81):
        for b in range(81):
            t = add(a, b)
            assert step(trits[a], trits[b]) == trits[t]
            assert translate(1 << a, b) == 1 << t
    # Check the simultaneous generator action on both factors. Disjoint
    # support then extends this to every (corner, trit) coordinate.
    for c, p in enumerate(core):
        assert step(p, inv[c]) == identity
        assert all(p[i] == i for i in support)
        for j, m in enumerate(generators):
            t = ((1 if m < 8 else 2) * (3 ** B.index(m % 8)))
            assert step(p, moves[m]) == step(core[arcs[c][j]], trits[t])

    def coordinate(p):
        c = bytes(i if i in support else p[i] for i in identity)
        t = bytes(p[i] if i in support else i for i in identity)
        return ids[c], ti[t]

    def physical(c, t):
        return step(core[c], trits[t])

    def walk(p, n):
        seen = {p}
        frontier = {p}
        for _ in range(n):
            frontier = {step(x, moves[m]) for x in frontier for m in generators} - seen
            seen.update(frontier)
        return seen

    balls = [[0]*len(core) for _ in range(3)]
    for radius in range(3):
        for p in walk(identity, radius):
            c, t = coordinate(p)
            assert physical(c, t) == p
            balls[radius][c] |= 1 << t

    words = [(B[0], B[1]), (B[2], B[0]+8, B[3]), (B[1], B[2], B[3], B[0])]
    starts = []
    for word in words:
        p = identity
        for m in word:
            p = step(p, moves[m])
        starts.append((p, len(word)))
    arrivals = [(*coordinate(p), cost) for p, cost in starts]
    relative = lambda a, b: ids[step(inv[a], core[b])]
    masks, holes = union_masks(len(core), relative, balls, arrivals, budget=4)
    actual = {physical(c, t) for c, mask in enumerate(masks)
              for t in range(81) if (mask >> t) & 1}
    expected = set().union(*(walk(p, 4-cost) for p, cost in starts))
    assert actual == expected
    assert all((a ^ b) == (1 << 81)-1 for a, b in zip(masks, holes))
    print(f"Physical factor controls passed: {len(core)*len(generators)} core arcs, "
          f"6561 trit products, radius-2 union {len(actual)} distinct actions")
    if sys.argv[1:] in (["--full"], ["--cosets"], ["--paired"], ["--repeat"], ["--many"], ["--ceiling"], ["--grid"]):
        full_audit(core, arcs, trits, generators, inv, coordinate, physical, relative)
    else:
        assert not sys.argv[1:]


def full_audit(core, arcs, trits, generators, inv, coordinate, physical, relative):
    from global_checker_cells import HIST
    # Check each product-coordinate generator using the already verified
    # physical factors. The two coordinates advance simultaneously.
    nt = []
    for t in range(81):
        row = []
        for m in generators:
            w = 3**(B.index(m % 8))
            d = t//w % 3
            row.append(t + (((d + (1 if m < 8 else 2)) % 3)-d)*w)
        nt.append(row)
    dist = bytearray([255]) * (len(core)*81)
    dist[0] = 0
    queue = array("I", [0])
    for x in queue:
        c, t = divmod(x, 81)
        for a, b in zip(arcs[c], nt[t]):
            y = 81*a+b
            if dist[y] == 255:
                dist[y] = dist[x]+1
                queue.append(y)
    assert len(queue) == len(dist) and Counter(dist) == dict(enumerate(HIST))
    # Independent Bellman certificate: unit slope on every arc, and
    # every nonidentity coordinate has a descending neighbor.
    for x, d in enumerate(dist):
        c, t = divmod(x, 81)
        ds = [dist[81*a+b] for a, b in zip(arcs[c], nt[t])]
        assert min(ds) >= d-1 and (d == 0 or min(ds) == d-1)
    balls = [[0]*len(core) for _ in HIST]
    for x, d in enumerate(dist):
        c, t = divmod(x, 81)
        balls[d][c] |= 1 << t
    for r in range(1, len(balls)):
        balls[r] = [a | b for a, b in zip(balls[r-1], balls[r])]
    if sys.argv[1:] in (["--cosets"], ["--paired"], ["--repeat"], ["--many"], ["--ceiling"], ["--grid"]):
        from global_checker_arrival_cosets import audit
        return audit(core,trits,balls,relative,coordinate,sys.argv[1:] == ["--paired"],sys.argv[1] if sys.argv[1] in ("--many","--repeat","--ceiling","--grid") else None)
    real_receipt(balls, coordinate, relative, arcs, generators)
    panel(balls, coordinate, relative, generators)
    from global_checker_arrival_fan import pack
    pack(core, trits, balls, relative, coordinate)
    rng = Random(2311)
    starts = [(rng.randrange(len(core)), rng.randrange(81), rng.randrange(18, 24))
              for _ in range(8)]
    masks, holes = union_masks(len(core), relative, balls, starts, budget=23)
    outcomes = Counter()
    targets = [(rng.randrange(len(core)), rng.randrange(81)) for _ in range(512)]
    targets += [(c, t) for c, t, _ in starts]
    for c, t in targets:
        target = physical(c, t)
        expected = False
        for a, b, price in starts:
            p = physical(a, b)
            pinv = bytes(p.index(i) for i in range(60))
            ca, ta = coordinate(step(pinv, target))
            expected |= price + dist[81*ca+ta] <= 23
        assert bool((masks[c] >> t) & 1) == expected
        assert bool((holes[c] >> t) & 1) != expected
        outcomes[expected] += 1
    assert outcomes[True] and outcomes[False]
    print(f"Full subgroup audit: {len(dist)} distances, "
          f"{len(dist)*len(generators)} Bellman arcs, {len(targets)} physical union checks, "
          f"covered {outcomes[True]}, holes {outcomes[False]}, "
          f"sha256 {sha256(dist).hexdigest()}")


def real_receipt(balls, coordinate, relative, arcs, generators):
    """Compare all target bits to a separate forward propagation from actual entries."""
    from pathlib import Path
    from model import frames, play
    from global_checker_batch_generate import entry
    root = Path(__file__).parent / "results/family-wave/mixed-aligned"
    with (root/"receipts.tsv.paths").open() as paths, (root/"receipts.tsv").open() as rows:
        for i, (path, row) in enumerate(zip(paths, rows)):
            t, v, u, w, route = path.split()
            if len(route) > 5:
                break
        else:
            raise ValueError("missing multi-turn receipt")
    r, x = entry(t, v)
    s, y = entry(u, w)
    h = tuple(int(m, 16) for m in route)
    assert all(m in generators for m in h)
    p = play(identity, h)
    assert row.split() == [t, v, u, w, p.hex()]
    assert play(frames[r], x+h) == play(frames[s], y)
    entries = [(0, 0, len(x)), (*coordinate(p), len(y))]
    n = len(arcs)
    assert len(x) == len(y) == 13
    # Direct flood uses only forward arcs and individual generator trit
    # updates. It never calls the relative-action lookup or the ball table.
    frontier = [0]*n
    for c, t, _ in entries:
        frontier[c] |= 1 << t
    shifts = [(1 if m < 8 else 2)*3**B.index(m % 8) for m in generators]
    volumes = []
    for depth in range(11):
        masks, gaps = union_masks(n, relative, balls, entries, 13+depth)
        assert masks == frontier
        volumes.append(sum(m.bit_count() for m in masks))
        if depth == 10:
            break
        nxt = frontier[:]
        for c, mask in enumerate(frontier):
            if mask:
                for dest, shift in zip(arcs[c], shifts):
                    nxt[dest] |= translate(mask, shift)
        frontier = nxt
    assert not any(gaps)
    assert union_masks(n, relative, balls, entries[::-1] + entries, 23) == (masks, gaps)
    print("Receipt", i, "route", route, "union by radius", volumes,
          "overlap at radius 10", 2*933088-volumes[-1])


def panel(balls, coordinate, relative, generators):
    """Compute each relative alignment once, preserving per-receipt prices."""
    from pathlib import Path
    from itertools import zip_longest
    from model import frames, play
    from global_checker_batch_generate import entry
    from global_checker_multi_arrival_masks import FULL
    root = Path(__file__).parent / "results/family-wave/mixed-aligned"
    count = Counter()
    examples = {}
    with (root/"receipts.tsv.paths").open() as paths, (root/"receipts.tsv").open() as rows:
        for path, row in zip_longest(paths, rows):
            t, v, u, w, route = path.split()
            r, x = entry(t, v)
            s, y = entry(u, w)
            h = tuple(int(m, 16) for m in route)
            assert all(m in generators for m in h)
            p = play(identity, h)
            assert row.split() == [t, v, u, w, p.hex()]
            assert play(frames[r], x+h) == play(frames[s], y)
            key = coordinate(p), len(x), len(y)
            count[key] += 1
            examples.setdefault(key, []).append(path.strip())
    assert sum(count.values()) == 29988
    for budget in (22, 23):
        hist = Counter()
        for ((c, t), a, b), copies in count.items():
            left, right = balls[min(11, budget-a)], balls[min(11, budget-b)]
            misses = sum((FULL ^ (m | translate(right[relative(c, i)], t))).bit_count()
                         for i, m in enumerate(left) if m != FULL)
            hist[misses] += copies
            if budget == 22 and misses == 0:
                print("Complete at 22", examples[(c, t), a, b])
        if budget == 23:
            assert hist == {0: 29988}
        print("Panel", budget, "alignment/price keys", len(count),
              "missing positions per receipt", sorted(hist.items()))


if __name__ == "__main__":
    main()
