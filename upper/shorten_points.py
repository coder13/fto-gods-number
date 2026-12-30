"""Replace exactly the 32-turn words by independently replayed shorter words.

Run from data/upper. --cutoff writes the rescue TSV by running solve-list.
Without --cutoff the TSV must already exist. Safe to pipe stdout to a new
TSV. Pass the result and original .starts to point_cert.py --flexible.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess as sp
import sys

from convert import record
from uniform_blocks import BIN


def load(path):
    data = path.read_bytes()
    rows = data.decode().splitlines()
    results = dict(r.split('\t') for r in rows)
    assert len(results) == len(rows)
    print(path.name, len(rows), 'sha256', sha256(data).hexdigest(), file=sys.stderr)
    return results


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path)
    p.add_argument('rescue', type=Path)
    p.add_argument('--cutoff', type=int)
    a = p.parse_args()
    assert __debug__ and a.original.resolve() != a.rescue.resolve()
    src = load(a.original)
    long = [s for s, w in src.items() if len(w.split()) == 32]
    if a.cutoff:
        n = str(len(long))
        tasks = a.rescue.with_suffix('.input')
        tasks.write_text(''.join(f'{s} 1\n' for s in long))
        tmp = a.rescue.with_suffix('.partial')
        with tmp.open('wb') as f:
            if long:
                sp.run([BIN.parent/'solve-list', tasks, str(a.cutoff), '0', n,
                        '--rescue', n, n], stdout=f, check=True)
        tmp.replace(a.rescue)
    fixes = load(a.rescue)
    assert set(fixes) == set(long)
    lengths = Counter()
    for s in long:
        assert len(record(s+'\t'+src[s])[1]) == 32
        cost = len(record(s+'\t'+fixes[s])[1])
        assert cost <= 31
        lengths[cost] += 1
    print('replaced', len(fixes), 'lengths', sorted(lengths.items()), file=sys.stderr)
    src.update(fixes)
    assert src and max(len(w.split()) for w in src.values()) <= 31
    for s, w in src.items():
        print(s, w, sep='\t')


if __name__ == '__main__':
    main()
