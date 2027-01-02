"""Reconstruct the two imported cross-body receipts from the free-body ledger."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(TOP), str(TOP / 'residual23'), str(ROOT / 'lower/h200')]
from model import corner_tree, identity, play
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check


def main(panel):
    source = HERE / 'neighbor-wave196/bundle/free019846.txt.gz'
    body = bytes.fromhex(gzip.decompress(source.read_bytes()).decode().splitlines()[0].split()[1])
    corners = sorted(corner_tree())
    provenance = json.loads((panel / 'provenance.json').read_text())
    words = dict(line.split() for line in (panel / 'solutions.tsv').read_text().splitlines())
    assert provenance.keys() == words.keys()
    targets = []
    for key, (corner, action, path) in sorted(provenance.items()):
        p, c = ACTIONS[action]
        ip = bytes(p.index(j) for j in identity)
        ic = bytes(c.index(j) for j in identity)
        state = transform(play(corners[corner] + body, tuple(path)), ip, ic)
        assert hashlib.sha256(state).hexdigest() == key
        word = tuple(int(x, 16) for x in words[key])
        assert len(word) <= 23
        check(state, word)
        targets.append(f'{key}\t{state.hex()}\n')
    assert (panel / 'targets.tsv').read_text() == ''.join(targets)
    print('replayed', len(targets), 'cross-body receipts')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('panel', type=Path)
    main(parser.parse_args().panel.resolve())
