"""Count the first two neighborhoods of the disjoint far and one bases.

Run after extended_check.py short-eleven and short-one. The claim about
the central bases uses both independent orbit checks and both replays.
"""
from operator import itemgetter
from pathlib import Path

from convert import initial, project, rows
from corner_rows import all_corners
from extended_check import corners, transformations


def main():
    start = set()
    for prefix, count in [("far", 59964), ("one", 32544)]:
        lines = Path(prefix + "-bases.txt").read_text().splitlines()
        assert len(lines) == count
        for line in lines:
            x = project(list(map(int, line)))
            assert x[:24] == initial[:24] and x[24:] not in start
            start.add(x[24:])
    # A turn back into the checked base set may move the reference
    # corner. Check that the twelve pure frame changes restore it and
    # preserve the union of bases. All checks use exact byte strings.
    canonical = corners()
    frames = [(head, tail) for head, tail, col in transformations()
              if col[:60] == bytes(range(60))]
    assert len(frames) == 12
    for head, tail in frames:
        assert all(bytes(tail(b)) in start for b in start)
    spatial = all_corners()
    for x in spatial:
        assert sum(bytes(head(x)) in canonical for head, _ in frames) == 1
    moves = []
    for m, p in enumerate(rows[:16]):
        assert sorted(p[24:]) == list(range(24,60))
        assert all(rows[m ^ 8][p[j]] == j for j in range(60))
        moves.append(itemgetter(*(j - 24 for j in p[24:])))
    print("frames", len(frames), "corners", len(spatial), "canonical", len(canonical))
    seen = set()
    layer = start
    print("radius bound new_bases cumulative_bases cumulative_fixed_corner")
    for d in range(3):
        assert seen.isdisjoint(layer)
        if d == 2:
            total = len(seen) + len(layer)
            print(d, 29+d, len(layer), total, 960 * total)
            break
        seen.update(layer)
        print(d, 29+d, len(layer), len(seen), 960 * len(seen), flush=True)
        layer = {bytes(move(x)) for x in layer for move in moves}
        layer.difference_update(seen)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    main()
