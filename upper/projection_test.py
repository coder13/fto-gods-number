"""Sample single-entrance failure masks from the depth-16 complete-key database.

Run from the data directory, with anchors.bin, native-key.bin and the counts
file present. This samples framed target endpoints with random B colours.
It does not measure correlations between different entrances to one start.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from mmap import ACCESS_READ, mmap
from pathlib import Path
from random import Random
from statistics import mean, median

N_KEYS = 369600
N_CORNERS = 11520
N_PATTERNS = 460 * 81
NORM_OFFSET = 3 + 24 * 16 + 27 * 82 + 12 * 81
RANK_OFFSET = NORM_OFFSET + N_PATTERNS * 58 + N_CORNERS * 16 + N_CORNERS * 81 * 2
SYM_OFFSET = RANK_OFFSET + (1 << 24)
NATIVE_FACES = (2, 4, 6, 0, 7, 1, 5, 3)


def chen_a_generators():
    # Chen numbers centre slots in B-face order, then by the axis with
    # absolute coordinate 5. Independently reconstruct face-turn gathers.
    normals = list(product((1, -1), repeat=3))
    axes = ((5, 2, 2), (2, 5, 2), (2, 2, 5))
    centres = [tuple(x * y for x, y in zip(normals[f], axis))
               for f in (1, 2, 4, 7) for axis in axes]
    generators = set()
    for f in (0, 3, 5, 6):
        n = normals[f]
        for axes_order in ((1, 2, 0), (2, 0, 1)):
            gather = []
            for p in centres:
                local = [x * y for x, y in zip(n, p)]
                source = (tuple(n[i] * local[j] for i, j in enumerate(axes_order))
                          if sum(local) > 3 else p)
                gather.append(centres.index(source))
            generators.add(tuple(gather))
    return generators


def corner_permutations(path):
    native = path.read_bytes()
    moves = [native[60 * j:60 * (j + 1)] for j in range(1, 17)]
    b_sites = [36 + 3 * NATIVE_FACES[f] + i for f in (1, 2, 4, 7) for i in range(3)]
    a_moves = [m for j, m in enumerate(moves) if 0x2727 >> j & 1]
    generators = [tuple(b_sites.index(m[s]) for s in b_sites) for m in a_moves]
    assert set(generators) == chen_a_generators()
    ident = tuple(range(12))
    queue = [ident]
    seen = {ident}
    for p in queue:
        for g in generators:
            u = tuple(p[v] for v in g)
            if u not in seen:
                seen.add(u)
                queue.append(u)
    assert len(queue) == N_CORNERS

    # Recover the invariant pairing of B-centre slots by testing each
    # possible mate for slot zero. Each pair follows one whole corner.
    partitions = []
    for pair in combinations(range(12), 2):
        if pair[0] != 0:
            break
        images = {tuple(sorted((p[pair[0]], p[pair[1]]))) for p in queue}
        if len(images) == 6 and len({j for a in images for j in a}) == 12:
            partitions.append(sorted(images))
    pairs, = partitions
    pair_of = {slot: i for i, pair in enumerate(pairs) for slot in pair}
    by_permutation = defaultdict(list)
    for p in queue:
        signature = tuple(pair_of[p[j]] for j, _ in pairs)
        by_permutation[signature].append(p)
    assert len(by_permutation) == 360
    assert all(len(group) == 32 for group in by_permutation.values())
    return pairs, list(by_permutation.values())


def colour_orbits(pairs, actions):
    index = {}
    representatives = []
    sizes = []
    pair_types = list(combinations_with_replacement(range(4), 2))
    for pattern in combinations_with_replacement(pair_types, 6):
        if any(sum(pair.count(c) for pair in pattern) != 3 for c in range(4)):
            continue
        # These two operations generate the four cosets of the even
        # pair-permutation, even-flip group in the full matching group.
        for swap_pairs, flip in product((False, True), repeat=2):
            ordered = list(pattern)
            if swap_pairs:
                ordered[0], ordered[1] = ordered[1], ordered[0]
            if flip:
                ordered[0] = ordered[0][::-1]
            candidate = bytearray(12)
            for (i, j), (a, b) in zip(pairs, ordered):
                candidate[i], candidate[j] = a, b
            candidate = bytes(candidate)
            if candidate in index:
                continue
            orbit = {bytes(candidate[i] for i in p): p for p in actions}
            assert not any(x in index for x in orbit)
            number = len(representatives)
            representatives.append(candidate)
            sizes.append(len(orbit))
            for colours, p in orbit.items():
                index[colours] = number, p
    histogram = Counter(sizes)
    assert len(representatives) == 66 and len(index) == N_KEYS
    assert histogram == {640: 6, 1440: 6, 1920: 6, 2880: 8, 5760: 24, 11520: 16}
    print(f"colour orbits {len(representatives)} histogram {dict(sorted(histogram.items()))}")
    return index, representatives


def inverse(p):
    out = [0] * len(p)
    for i, v in enumerate(p):
        out[v] = i
    return tuple(out)


def fails(ranks, sym, counts, slot, ways, colours, inv_corner):
    packed = sum(colours[i] << (2 * j) for j, i in enumerate(inv_corner))
    rank = ranks[packed]
    assert rank < N_KEYS
    return not any(counts[slot * N_KEYS * 4 + 4 * sym[way * N_KEYS + rank]] == 0
                   for way in ways)


def verify_transport(actions, orbits, reps, ranks, sym, counts, slot, ways, colours):
    rep, gather = orbits[colours]
    representative = reps[rep]
    assert bytes(representative[i] for i in gather) == colours
    mask = {c: fails(ranks, sym, counts, slot, ways, representative, inverse(c))
            for c in actions}
    inv_gather = inverse(gather)
    for c in actions:
        # xb * c^-1 = rep * g * c^-1 = rep * (c * g^-1)^-1.
        pulled = tuple(c[i] for i in inv_gather)
        assert mask[pulled] == fails(ranks, sym, counts, slot, ways, colours, inverse(c))


def projected_sample(corners, ranks, sym, counts, slot, ways, colours):
    misses = []
    for group in corners:
        failures = 0
        for p in group:
            failures += fails(ranks, sym, counts, slot, ways, colours, p)
        misses.append(failures)
    return sum(misses) / N_CORNERS, sum(n > 0 for n in misses) / 360, sum(n == 32 for n in misses) / 360


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("counts", type=Path, nargs="?", default=Path("repeat-away-counts16-96.bin"))
    parser.add_argument("--samples-per-shape", type=int, default=4)
    args = parser.parse_args()
    rng = Random(20261230)
    pairs, corners = corner_permutations(Path("native-key.bin"))
    actions = [p for group in corners for p in group]
    orbits, reps = colour_orbits(pairs, actions)
    with Path("anchors.bin").open("rb") as anchor_file, args.counts.open("rb") as count_file:
        anchor_map = mmap(anchor_file.fileno(), 0, access=ACCESS_READ)
        count_map = mmap(count_file.fileno(), 0, access=ACCESS_READ)
        anchor = memoryview(anchor_map).cast("I")
        counts = memoryview(count_map).cast("I")
        assert anchor[0] == 0x414e4331 and len(counts) == 27 * N_KEYS * 4
        ranks = anchor[RANK_OFFSET:SYM_OFFSET]
        sym = anchor[SYM_OFFSET:]
        assert len(sym) == 24 * N_KEYS
        patterns = defaultdict(list)
        for i in range(N_PATTERNS):
            p = NORM_OFFSET + 58 * i
            q, n = anchor[p] >> 8, anchor[p] & 255
            patterns[q].append(tuple(anchor[j] >> 8 for j in range(p + 1, p + 1 + n)))
        totals = defaultdict(list)
        for q, options in sorted(patterns.items()):
            rows = []
            for i in range(args.samples_per_shape):
                ways = rng.choice(options)
                colours = bytes(rng.sample([0, 1, 2, 3] * 3, 12))
                rows.append(projected_sample(corners, ranks, sym, counts, q, ways, colours))
                if i == 0:
                    verify_transport(actions, orbits, reps, ranks, sym, counts, q, ways, colours)
            totals[len(options[0])].extend(rows)
            print(f"shape {q:2d} ways {len(options[0]):2d} "
                  + " ".join(f"{mean(column):.4f}" for column in zip(*rows)), flush=True)
        print(f"exact mask transport verified for {len(patterns)} sampled endpoints")
        for ways, rows in sorted(totals.items()):
            print(f"ways {ways:2d} samples {len(rows):3d} mean exact / any flip / all flips "
                  + " ".join(f"{mean(column):.4f}" for column in zip(*rows))
                  + f" median any {median(row[1] for row in rows):.4f}")


if __name__ == "__main__":
    main()
