"""Replay the inverse-panel additions in both independent puzzle models."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from extend23 import check
from model import corner_tree, require
from run import parse


def verify(index, witnesses):
    rows = [line.split() for line in index.read_text().splitlines()]
    corners = sorted(corner_tree())
    require(len(corners) == 11520, 'corner count')
    seen = set()
    for line in witnesses.read_text().splitlines():
        z, i, source, source_row, frame, path = line.split()
        z, i = int(z), int(i)
        require(0 <= z < len(rows) and 0 <= i < len(corners) and (z,i) not in seen,
                'duplicate or invalid destination')
        key, raw, direct, added = rows[z]
        require(len(raw) == len(key) == 72, 'body width')
        w = [] if path == '-' else parse(path)
        check(corners[i] + bytes.fromhex(raw), w)
        seen.add((z,i))
    require(len(seen) == sum(int(r[3]) for r in rows), 'count mismatch')
    return len(seen), sha256(witnesses.read_bytes()).hexdigest()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('index', type=Path)
    p.add_argument('witnesses', type=Path)
    a = p.parse_args()
    t = perf_counter()
    print('verified', *verify(a.index, a.witnesses), 'seconds', round(perf_counter()-t,3))
