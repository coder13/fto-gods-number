"""Validate the small saved files without requiring the three large GPU inputs.

The full replay still needs the ORW1 database. This check validates the
accounting and detour partition, and regenerates the final Lean certificate
from the physical solution list using both puzzle implementations.
"""
from collections import Counter
import gzip
import hashlib
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
LOG = HERE / 'results' / 'repair'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def frontier(name, count):
    raw = (LOG / name).read_bytes()
    assert struct.unpack_from('<6I', raw) == (0x31465242, 1, 0, 369600, 22, count)
    assert len(raw) == 24 + 8 * (count + 81)
    rows = struct.iter_unpack('<II', raw[24:])
    seen, points = set(), set()
    for _ in range(81):
        q, n = next(rows)
        assert q < 37260 and q not in seen
        seen.add(q)
        for _ in range(n):
            b, c = next(rows)
            assert c < 11520 and b < (1 << 24)
            assert Counter((b >> i) & 3 for i in range(0, 24, 2)) == {i: 3 for i in range(4)}
            points.add((q, c, b))
    assert next(rows, None) is None and len(points) == count
    return seen, points


def progression(name, n, depths):
    hist = Counter()
    steps = re.findall(r'^depth (\d+) covered (\d+) open (\d+) ',
                       (LOG / name).read_text(), re.M)
    assert [int(d) for d, _, _ in steps] == depths
    for d, k, after in steps:
        assert n == int(k) + int(after)
        hist[int(d)] += int(k)
        n = int(after)
    return hist, n


def main():
    for name, src in [('ring1.8.brf', 'file.sha'), ('c12.brf', 'traced.log'),
                      ('all.txt', 'traced.log')]:
        assert digest((LOG / name).read_bytes()) + '  ' + name in (LOG / src).read_text().splitlines()
    assert 'verified complete keys 355812' in (LOG / 'front.log').read_text()
    for name in ('front.log', 'ordered.log'):
        assert 'all-matched' in (LOG / name).read_text().splitlines()
    for name, n, good, remaining in [('physical.log', 118901155, 118893429, 7726),
                                     ('complete.log', 7726, 7726, 0)]:
        line, = (s for s in (LOG / name).read_text().splitlines() if s.startswith('initial '))
        assert line.startswith(f'initial {n} verified {good} remaining {remaining} lengths [')
        counts = list(map(int, line.split('[')[1][:-1].split(', ')))
        assert len(counts) == 23 and sum(counts) == good
    _, n = progression('ordered.log', 118901155, list(range(9)))
    assert n == 7726
    expected, n = progression('traced.log', n, [6, 7, 8, 9, 9, 10, 10, 11, 11, 12, 12])
    assert n == 3
    groups, original = frontier('ring1.8.brf', 7726)
    final_groups, rest = frontier('c12.brf', 3)
    assert groups == final_groups and rest <= original
    actual = Counter()
    for line in (LOG / 'all.txt').read_text().splitlines():
        q, c, b, d, path = map(int, line.split())
        assert 0 <= d <= 12 and 0 <= path >> 48 < 37260
        assert (path & ((1 << 48) - 1)) < (1 << (4*d))
        original.remove((q, c, b))
        actual[d] += 1
    assert original == rest and actual == expected
    print('118,893,429 early replays recorded, 7,723 detours and 3 extra starts reconciled')
    data = gzip.decompress((LOG / 'complete.tsv.gz').read_bytes())
    assert digest(data) == '233edec335d9218b31499abc098e559adb9b2e00c33554642d92bb1e0975e919'
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'complete.tsv'
        path.write_bytes(data)
        lean = subprocess.check_output([sys.executable, '-B', HERE / 'repair_verify.py', path])
    assert lean == (HERE.parent / 'lean' / 'Fto' / 'RepairTail.lean').read_bytes()
    print('7,726 late solutions verified, regenerated Lean source matches byte for byte')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('do not disable assertions')
    main()
