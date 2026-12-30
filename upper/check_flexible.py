"""Bind the physical pointwise residuals to the committed Lean batches.

From data/upper, --pack archives the exact .starts rows, including repeats,
in the order used by rank_checkpoint.py. Verification needs just the small
archive and Lean sources. With --ledger, bind *each* group's starts to the
recheck transcript, including groups with zero rows. This does not certify
the upstream sieve or the provenance of that transcript.
"""
import gzip
import re
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from all_blocks import file
from check_words import unpack
from convert import project
from rank_checkpoint import batches


def archive(until):
    out = bytearray()
    for i, j in batches(until):
        tag = f'{i}-{j}'
        data = file(tag, 'starts').read_bytes()
        out.extend(f'{tag} {len(data)}\n'.encode())
        out.extend(data)
    return gzip.compress(bytes(out), compresslevel=9, mtime=0)


def verify(path, until, ledger):
    rows = {}
    counts = Counter()
    source = sha256()
    packed = sha256()
    slots = set()
    total = 0
    reports = None
    if ledger:
        reports = iter(line.split() for line in ledger.read_text().splitlines()
                       if line.startswith('residual '))
    with gzip.open(path, 'rb') as f:
        for i, j in batches(until):
            tag, size = f.readline().decode().split()
            assert tag == f'{i}-{j}' and int(size) >= 0
            data = f.read(int(size))
            assert len(data) == int(size)
            lines = data.splitlines(keepends=True)
            if reports is not None:
                report = next(reports)
                assert report[:6] == ['residual', str(len(lines)), 'sha256',
                                     sha256(data).hexdigest(), 'misses', '0'], tag
            source.update(data)
            for row in lines:
                assert re.fullmatch(rb'[0-9]+ [0-7]{72}\n', row)
                slot, raw = row.split()
                assert rows.setdefault(raw, row) == row
                slots.add(int(slot))
                total += 1
        assert not f.read(1)
    if reports is not None:
        assert next(reports, None) is None
    assert rows
    lanes = unpack('FlexibleWords', with_word=True, folder='FlexiblePages')
    seen = set()
    for raw, (state, word, frame) in zip(rows, lanes, strict=True):
        assert state == project([v - 48 for v in raw])
        assert state not in seen
        seen.add(state)
        counts[len(word)] += 1
        packed.update(state + bytes([frame, len(word)]) + word)
    print('blocks', until, 'slots', len(slots), 'sources', source.hexdigest())
    print('rows', total, 'unique', len(rows), 'starts sha256',
          sha256(b''.join(rows.values())).hexdigest())
    print('native', len(seen), 'lengths', sorted(counts.items()), 'sha256', packed.hexdigest())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--until', type=int, default=766)
    parser.add_argument('--ledger', type=Path)
    parser.add_argument('--pack', action='store_true')
    args = parser.parse_args()
    assert __debug__ and 0 < args.until <= 766
    if args.pack:
        args.archive.write_bytes(archive(args.until))
    verify(args.archive, args.until, args.ledger)
