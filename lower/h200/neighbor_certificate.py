"""Build one independently replayed neighbour certificate from positive ledgers.

The target is a canonical noncorner body adjacent to the specified source.
No search results are altered. A partial candidate is never published.
"""
import argparse
import gzip
import hashlib
from operator import itemgetter
from pathlib import Path

from coverage_probe import selected_bodies
from ledger import verify
from model import corner_tree, identity, moves, solved, step
from neighbor_seeds import (ACTIONS, TAIL, canonical, eligible,
                            simplify_neighbor, transform_body)
from run import fmt, parse

HERE = Path(__file__).resolve().parent


def rename_moves(g):
    p, _ = ACTIONS[g]
    inv = bytes(p.index(i) for i in identity)
    return [moves.index(step(inv, step(m, p))) for m in moves]


def collect(source, move):
    folder = HERE/'results/runpod-a40/target-ledgers'
    with gzip.open(folder/f'{source}.txt.gz', 'rt') as f:
        tag, raw = f.readline().split()
        if tag != 'FTO1':
            raise ValueError('invalid source')
        source_body = bytes.fromhex(raw)
    target, _ = canonical(step(solved[:24]+source_body, moves[move])[24:])
    _, known = selected_bodies()
    if target in {canonical(b)[0] for b in known}:
        raise ValueError('target already in selected catalogue')
    corners = sorted(corner_tree())
    index = {c:i for i,c in enumerate(corners)}
    words = {}

    def offer(i, word):
        word = tuple(word)
        if i not in words or (len(word),word) < (len(words[i]),words[i]):
            words[i] = word

    for path in sorted(folder.glob('*.txt.gz')):
        with gzip.open(path, 'rt') as f:
            tag, raw = f.readline().split()
            if tag != 'FTO1':
                raise ValueError('invalid ledger')
            body = bytes.fromhex(raw)
            matches = []
            for m in range(16):
                nextbody = step(solved[:24]+body,moves[m])[24:]
                key,g = canonical(nextbody)
                if key == target:
                    matches.append((m,g))
            if not matches:
                continue
            rows = [parse(line) for line in f.read().splitlines()]
            if len(rows) != len(corners) or any(len(w)>23 for w in rows):
                raise ValueError('invalid rows')
            for m,g in matches:
                p,c = ACTIONS[g]
                get = itemgetter(*p[:24])
                translate = c+TAIL
                rename = rename_moves(g)
                moveget = itemgetter(*moves[m][:24])
                for corner,w in zip(corners,rows,strict=True):
                    if not eligible(w,True) & (256 | (1<<(m%8))):
                        continue
                    v = simplify_neighbor(m,w,True)
                    if v is None:
                        raise ValueError('invalid shortening')
                    dest = bytes(get(bytes(moveget(corner)))).translate(translate)
                    offer(index[dest],[rename[z] for z in v])

    # All images under the target stabilizer are valid for this same body.
    base_words = list(words.items())
    for g,(p,c) in enumerate(ACTIONS):
        if transform_body(target,g) != target:
            continue
        get = itemgetter(*p[:24])
        rename = rename_moves(g)
        translate = c+TAIL
        for i,w in base_words:
            dest = bytes(get(corners[i])).translate(translate)
            offer(index[dest],[rename[z] for z in w])
    return target, corners, words


def build(source, move):
    target, corners, words = collect(source,move)
    if len(words) != len(corners):
        raise ValueError(f'partial target: {len(words)}/{len(corners)}')
    data = gzip.compress(('FTO1 '+target.hex()+'\n'+
                          ''.join(fmt(words[i])+'\n' for i in range(len(corners)))).encode(),mtime=0)
    record = verify(-1,data)
    return data, record


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=int)
    ap.add_argument('move',type=int,choices=range(16))
    ap.add_argument('output',type=Path)
    a = ap.parse_args()
    data,record = build(a.source,a.move)
    with a.output.open('xb') as f:
        f.write(data)
    print('verified',record,'sha256',hashlib.sha256(data).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
