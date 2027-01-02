"""Recheck a probe31 TSV on the native model. No solver or GPU required.

Use --original to require the exact 157,254 states of the original Lean
slices in their original order. --input checks a physical sticker list.
--count checks cardinality only, for the random pilot. This checks solutions,
not the rule that selected the random sample or global coverage.
"""
from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import chain
from pathlib import Path

from check_words import unpack
from convert import record


def verify(a):
    raw = a.tsv.read_bytes()
    if a.tsv.suffix == '.gz':
        raw = gzip.decompress(raw)
    expected = None
    if a.original:
        expected = (s for s, _ in chain(unpack('Extended'), unpack('Remaining')))
    if a.input:
        source = a.input.read_bytes()
        print('source sha256', sha256(source).hexdigest())
        expected = (line.split()[0] for line in source.decode().splitlines())
    seen = set()
    lengths = Counter()
    for line in raw.decode().splitlines():
        s, w, _ = record(line)
        assert len(w) <= a.bound and s not in seen
        if expected is not None:
            state = s.to_bytes(60, 'little') if a.original else line.split()[0]
            assert state == next(expected), len(seen)
        seen.add(s)
        lengths[len(w)] += 1
    if expected is not None:
        assert next(expected, None) is None
    assert seen and (a.count is None or len(seen) == a.count)
    if a.original:
        assert len(seen) == 157254
    print('distinct', len(seen), 'lengths', sorted(lengths.items()),
          'sha256', sha256(raw).hexdigest())


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('tsv', type=Path)
    p.add_argument('--bound', type=int, default=31, choices=range(1, 32))
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--original', action='store_true')
    mode.add_argument('--input', type=Path)
    mode.add_argument('--count', type=int)
    assert __debug__
    verify(p.parse_args())
