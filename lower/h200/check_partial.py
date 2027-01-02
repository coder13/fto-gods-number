"""Verify a partial or complete family of physical solution witnesses."""
import argparse
import gzip
from collections import Counter
from pathlib import Path

from audit_rows import corners
from model import frames, play, require, solved, step
from positive import convert, stickers32
from run import parse


def check(path, base):
    body = play(solved, parse(base))[24:]
    universe = corners()
    turns = stickers32.moves()
    goals = {step(stickers32.SOLVED, r) for r in stickers32.frames()}
    counts = Counter()
    seen = set()
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as f:
        for line in f:
            key, raw, text = line.rstrip('\n').split('\t')
            c = bytes.fromhex(key)
            x = bytes(map(int, raw))
            require(c in universe and c not in seen, 'duplicate or illegal corner')
            require(len(x) == 72 and max(x) < 8 and convert.project(x) == c+body,
                    'wrong physical start')
            word = text.split()
            require(len(word) <= 23, 'word too long')
            native = []
            for token in word:
                x = step(x, turns[token])
                native.append(convert.move(token))
            require(x in goals and play(c+body, native) in frames, 'failed replay')
            seen.add(c)
            counts[len(word)] += 1
    require(seen, 'empty witness set')
    return seen, counts, universe-seen


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('witnesses', type=Path)
    ap.add_argument('--catalogue', type=Path, required=True)
    ap.add_argument('--family', type=int, required=True)
    a = ap.parse_args()
    require(a.family >= 31, 'additional family required')
    base = a.catalogue.read_text().splitlines()[a.family-31].split()[2]
    seen, counts, missing = check(a.witnesses, base)
    print('verified', len(seen), 'lengths', sorted(counts.items()),
          'unresolved', len(missing))
    for c in sorted(missing):
        print(c.hex())
