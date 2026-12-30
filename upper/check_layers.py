"""Audit the union of the folded mixed, sum-48, and minimum layers.

Run from data/upper with python3 -B ../../upper/check_layers.py.
Pass a prefix of the minimum layers as positional arguments for a partial audit.
Marginals come from the joint count and the route and minimum censuses.
Intersections use the native 576-element action on the shared folded rows.
"""
from argparse import ArgumentParser
from collections import Counter
from heapq import merge
from itertools import groupby
from pathlib import Path
import re
from struct import unpack

from check_mixed import audit_residual, verify_words
from convert import initial, project
from extended_check import transformations


MINIMA = (4, 6, 8, 9, 11)
CORNERS = 960
CONTROLS = 144
DIGITS = re.compile(rb"[0-7]{72}\n")


def mixed_marginal():
    """Count both orientations of a depth-11/depth-10 pair from joint.bin."""
    sizes, totals, depth_eleven, links = [], [], [], []
    with Path("joint.bin").open("rb") as source:
        def read_words(count):
            return unpack(f"<{count}I", source.read(4 * count))

        n, = read_words(1)
        assert n == 10568
        for _ in range(n):
            size, count = read_words(2)
            row = read_words(2 * count)
            sizes.append(size)
            totals.append(sum(row[1::2]))
            depth_eleven.append(row[1] if row and row[0] == 0 else 0)
            links.append(read_words(81))
        assert not source.read(1)
    assert sum(sizes) == 2956800
    assert sum(size * eleven for size, eleven in zip(sizes, depth_eleven)) == 96
    total = 2 * CORNERS * sum(
        size * eleven * sum(totals[j] - depth_eleven[j] for j in opposite)
        for size, eleven, opposite in zip(sizes, depth_eleven, links)
    )
    assert total == 41153495040
    return total


def marginals(layers):
    route_rows = Path("routes48.log").read_text().split("pairs by_labels ")
    rows = route_rows[1].splitlines()[1:]
    total = 0
    for cost, row in enumerate(rows[:49]):
        actual, _, count, _ = map(int, row.split())
        assert actual == cost
        assert cost != 0 or count == CORNERS * CONTROLS
        total += count
    assert rows[49] == f"through 48 by_endpoints {total}"
    counts = {
        "mixed": mixed_marginal(),
        "fold48": total - CORNERS * CONTROLS,
    }
    rows = Path("minimum.log").read_text().splitlines()
    assert rows[0] == "minimum equal unequal cumulative"
    for minimum in layers:
        actual, equal, unequal, _ = map(int, rows[minimum + 1].split())
        assert actual == minimum
        counts[f"min{minimum}"] = equal + unequal
    return counts


def checked_rows(name, expected, controls):
    report = Path(f"{name}.log").read_text().splitlines()[-1]
    match = re.fullmatch(r"bases (\d+) direct 144 remaining orbits (\d+) retained (\d+)", report)
    assert match, (name, report)
    bases, orbits, retained = map(int, match.groups())
    assert retained == CONTROLS + 12 * orbits
    assert bases * CORNERS == expected + CONTROLS * CORNERS
    path = Path(f"{name}.txt")
    assert path.stat().st_size == retained * 73
    previous = b""
    found_controls = 0
    with path.open("rb") as source:
        for row in source:
            assert DIGITS.fullmatch(row) and row > previous, (name, row)
            previous = row
            if row in controls:
                found_controls += 1
            else:
                yield row
    assert found_controls == CONTROLS, (name, found_controls)


def overlaps(counts, controls, group):
    rotations = [tail for _, tail, col in group if col[:60] == bytes(range(60))]
    assert len(rotations) == 12
    rows = [checked_rows(name, count, controls) for name, count in counts.items()]
    streams = enumerate(rows)
    # Bind the tag to its own stream before merging the sorted rows.
    def tagged_rows(index, stream):
        for row in stream:
            yield row, index

    found = {}
    for row, matches in groupby(merge(*(tagged_rows(i, stream) for i, stream in streams)),
                               key=lambda member: member[0]):
        membership = tuple(i for _, i in matches)
        if len(membership) == 1:
            continue
        state = project([x - 48 for x in row[:-1]])
        assert state[:24] == initial[:24]
        tail = state[24:]
        orientations = {bytes(permutation(tail)) for permutation in rotations}
        assert len(orientations) == 12
        rep = min(orientations)
        if rep in found:
            previous, weight, seen = found[rep]
            assert previous == membership and tail not in seen
            seen.add(tail)
        else:
            orbit = {bytes(permutation(rep)).translate(col) for _, permutation, col in group}
            assert 576 % len(orbit) == 0
            found[rep] = membership, len(orbit), {tail}

    intersections = Counter()
    for membership, weight, seen in found.values():
        assert len(seen) == 12
        intersections[membership] += CORNERS * weight
    return intersections


def main(layers):
    counts = marginals(layers)
    controls = set(Path("deep0-bases.txt").read_bytes().splitlines(keepends=True))
    assert len(controls) == CONTROLS
    group = transformations()
    shared = overlaps(counts, controls, group)
    names = list(counts)
    for membership, count in sorted(shared.items()):
        print("shared by", "+".join(names[i] for i in membership), count)

    cumulative = CONTROLS * CORNERS
    print("direct controls", cumulative)
    for index, (name, count) in enumerate(counts.items()):
        prior = sum(weight for membership, weight in shared.items()
                    if index in membership and membership[0] < index)
        assert 0 <= prior <= count
        cumulative += count - prior
        print(name, "marginal", count, "overlap with prior", prior,
              "added", count - prior, "cumulative", cumulative)
    print("union", cumulative)

    residual = set()
    for name in counts:
        transfer = Path(f"{name}-transfer.log").read_text().splitlines()[-1]
        m = re.fullmatch(r"union left (\d+)", transfer)
        assert m, (name, "incomplete transfer", transfer)
        left = Path(f"{name}-left.txt")
        with left.open("rb") as source:
            assert sum(1 for _ in source) == int(m[1]), name
        residual.update(audit_residual(name, group))
    verify_words(residual)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("layers", type=int, nargs="*", default=MINIMA)
    args = parser.parse_args()
    if tuple(args.layers) != MINIMA[:len(args.layers)]:
        parser.error(f"layers must be a prefix of {MINIMA}")
    main(args.layers)
