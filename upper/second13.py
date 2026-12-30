"""Select two-anchor 23-turn certificates from the recorded 13-turn anchors.

Run from the repository root: python3 upper/second13.py
The two outputs are ordered by ring and primary key. Each <BHHI record gives
the ring, the H page number, the lane in that page, and the source row number
of the alternate in seven/new13-1-11.bin. second13.bin uses only corner
separation. second13-edge.bin contains the exact-mask supplements, with
consecutive rows for keys needing multiple alternates. --stats skips writing.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import Struct

from audit_tails import add, coordinate, flip, neg, tails
from key_pages import WIDTH
from multi_anchor import EXPECTED, ROW
from orbit13 import I, prod

WITNESS = Struct('<BHHI')

# A primary-reference tail (c, e) stays open under the alternate when
# (delta*c, offset+e) is also a tail. Only I and flip can preserve the
# two possible corner rows. Check all their edge offsets, too.
TAIL_SET = frozenset(tails)
ALL = (1 << len(tails)) - 1
OVERLAP = {
    d: [
        sum(1 << i for i, (c, e) in enumerate(tails)
            if (prod(d, c), add[h][e]) in TAIL_SET)
        for h in range(81)
    ]
    for d in (I, flip)
}


def scan(data):
    records = [{} for _ in range(12)]
    for i, (ring, key, _, _, _, missing) in enumerate(ROW.iter_unpack(data)):
        entries = records[ring]
        if missing == 2489:
            assert key not in entries and 1 <= ring <= 11
            entries[key] = [i]
        elif entries[key] is not None:
            entries[key].append(i)
            if missing == 0:
                entries[key] = None
    assert sum(map(len, records)) == 1176863
    return records


def choose(data, candidates):
    _, _, primary, _, _, _ = ROW.unpack_from(data, candidates[0] * ROW.size)
    p, e = coordinate(primary)
    flip_p = prod(p, flip)
    checked = []
    for i in candidates[1:]:
        _, _, alternate, _, _, _ = ROW.unpack_from(data, i * ROW.size)
        q, f = coordinate(alternate)
        if q != p and q != flip_p:
            return 'different_corner', [i]
        mask = OVERLAP[I if q == p else flip][add[e][neg[f]]]
        checked.append((i, mask))
    for i, mask in checked:
        if not mask:
            return 'different_edge', [i]
    remaining = ALL
    useful = []
    for i, mask in checked:
        new = remaining & mask
        if new != remaining:
            useful.append(i)
            remaining = new
        if not remaining:
            return 'needs_multiple_alternates', useful
    return 'unclosed', []


COLUMNS = ('keys', 'closed_at_22', 'single', 'different_corner',
           'different_edge', 'needs_multiple_alternates', 'unclosed')


def run(data):
    records = scan(data)
    corner = bytearray()
    edge = bytearray()
    stats = Counter()
    print('ring', *COLUMNS)
    for ring in range(1, 12):
        keys = records[ring]
        counts = Counter(keys=len(keys))
        for lane, (_, candidates) in enumerate(sorted(keys.items())):
            if candidates is None:
                counts['closed_at_22'] += 1
            elif len(candidates) == 1:
                counts['single'] += 1
            else:
                kind, alternates = choose(data, candidates)
                counts[kind] += 1
                page, i = divmod(lane, WIDTH)
                output = corner if kind == 'different_corner' else edge
                for alternate in alternates:
                    output += WITNESS.pack(ring, page, i, alternate)
        assert counts['keys'] == sum(counts[k] for k in COLUMNS[1:])
        print(ring, *(counts[k] for k in COLUMNS))
        stats.update(counts)
    print('total', *(stats[k] for k in COLUMNS))
    assert stats['closed_at_22'] == sum(EXPECTED.values())
    outputs = {'second13.bin': corner, 'second13-edge.bin': edge}
    for filename, output in outputs.items():
        print(filename, len(output) // WITNESS.size, 'rows sha256', sha256(output).hexdigest())
    return outputs


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('data/upper'))
    parser.add_argument('--stats', action='store_true')
    args = parser.parse_args()
    with (args.data / 'seven/new13-1-11.bin').open('rb') as f:
        with mmap(f.fileno(), 0, access=ACCESS_READ) as data:
            outputs = run(data)
    if not args.stats:
        for filename, output in outputs.items():
            path = args.data / filename
            temp = path.with_suffix('.tmp')
            temp.write_bytes(output)
            temp.replace(path)


if __name__ == '__main__':
    main()
