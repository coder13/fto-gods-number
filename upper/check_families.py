"""Audit the four Lean tile lists without Lean builds or solution-word caches.

Run with an optional data/upper directory to compare the exception exports.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re

from check_bases import input_bases
from extended_check import corners, transformations

LEAN = Path(__file__).resolve().parents[1] / 'lean/Fto'
FAMILIES = (
    ('TileList', 'tiles', 38, 7788),
    ('WideList', 'wide', 12, 2448),
    ('Family11', 'extra11', 104, 27624),
    ('Family15', 'extra15', 3, 192),
)
EXPORTS = (
    ('opt20/combined-bases.txt', 10236),
    ('ring11-bases.txt', 30000),
    ('ring15-bases.txt', 408),
)


def tile_bases(module, definition):
    source = (LEAN / f'{module}.lean').read_text()
    names = re.search(rf'^def {definition} : List Tile := \[([^\]]+)\]', source, re.M)[1]
    for name in names.split(', '):
        source = (LEAN / 'Tiles' / f'{name}.lean').read_text()
        value = re.search(rf'^def {name} : Tile := ⟨(0x[0-9a-f]+),', source, re.M)[1]
        packed = int(value, 16).to_bytes(60, 'little')
        assert packed[:24] == bytes(24), name
        yield name, packed[24:]


def check_symmetry_table(group):
    """Compare the geometrically generated group to Lean's factored action."""
    source = (LEAN / 'Symmetry.lean').read_text()

    def rows(name):
        body = re.search(rf'def {name} : Array Row := #\[(.*?)\n\]', source, re.S)[1]
        return [
            tuple(int(value, 16).to_bytes(60, 'little') for value in row)
            for row in re.findall(r'⟨(0x[0-9a-f]+), (0x[0-9a-f]+),', body)
        ]

    rotations = rows('rotations')
    relabelings = rows('relabelings')
    identity = bytes(range(60))
    assert len(rotations) == 12 and len(relabelings) == 48
    assert all(colors == identity for _, colors in rotations)
    lean = {
        (bytes(relabel_sites[i] for i in rotation_sites), colors)
        for rotation_sites, _ in rotations
        for relabel_sites, colors in relabelings
    }
    geometric = {
        (bytes(head(identity[:24])) + bytes(tail(identity[24:])), colors[:60])
        for head, tail, colors in group
    }
    assert len(lean) == 576 and lean == geometric
    print('symmetries 576 (Lean table agrees with geometric generators)')


def digest(bases):
    return sha256(b''.join(sorted(bases))).hexdigest()


def compare_exports(root, families):
    exported = []
    for path, count in EXPORTS:
        bases = input_bases(root / path)
        assert len(bases) == count, path
        exported.append(bases)
        print(path, 'bases', len(bases), 'sha256', digest(bases))

    overlaps = []
    for (i, first), (j, second) in combinations(enumerate(exported), 2):
        overlap = len(first & second)
        overlaps.append(overlap)
        print('overlap', EXPORTS[i][0], EXPORTS[j][0], overlap)
    triple = len(set.intersection(*exported))
    assert overlaps == [2376, 216, 144] and triple == 144
    print('overlap across all three exports', triple)

    covered = set()
    for (path, _), bases, family in zip(
        EXPORTS, exported, (families[0] | families[1], families[2], families[3])
    ):
        assert bases - covered == family, path
        covered.update(bases)
    print('exception exports agree with each incremental Lean family and the full union')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?', type=Path)
    args = parser.parse_args()

    group = transformations()
    check_symmetry_table(group)
    corner_count = len(corners())
    print('fixed-corner arrangements', corner_count)

    families = []
    union = set()
    total_sizes = Counter()
    for module, definition, tile_count, base_count in FAMILIES:
        family = set()
        sizes = Counter()
        for name, base in tile_bases(module, definition):
            orbit = {bytes(tail(base)).translate(colors) for _, tail, colors in group}
            assert base == min(orbit), (name, 'nonminimal base')
            assert union.isdisjoint(orbit), (name, 'overlapping orbit')
            assert len(group) % len(orbit) == 0, (name, 'invalid orbit size')
            sizes[len(orbit)] += 1
            family.update(orbit)
            union.update(orbit)
        assert sum(sizes.values()) == tile_count and len(family) == base_count, definition
        families.append(family)
        total_sizes.update(sizes)
        print(definition, 'tiles', tile_count, 'orbit sizes', sorted(sizes.items()),
              'bases', len(family), 'fixed-corner starts', len(family) * corner_count)
        print(definition, 'sha256', digest(family))

    assert sum(total_sizes.values()) == 157
    assert len(union) == 38_052 and len(union) * corner_count == 36_529_920
    print('total tiles', sum(total_sizes.values()), 'orbit sizes', sorted(total_sizes.items()),
          'bases', len(union), 'fixed-corner starts', len(union) * corner_count)
    print('sha256 of sorted 36-byte base rows', digest(union))
    if args.data is not None:
        compare_exports(args.data, families)


if __name__ == '__main__':
    main()
