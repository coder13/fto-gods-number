"""Materialize selected pooled offers and merge existing indexed receipts."""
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
from model import corner_tree, identity, moves, step, play, frames
from neighbor_seeds import ACTIONS
from neighbor_transfer import ball
from extend_gaps import transform
from finalize import body_actions
from two_entry_screen import replacement
from wave_neighbor_cover import bundles


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rename(p):
    inv = bytes(p.index(j) for j in identity)
    return tuple(moves.index(step(inv, step(m, p))) for m in moves)


def main(screen, indices, out):
    data = json.loads(screen.read_text())
    manifest = {}
    for folder in bundles(data['stage']):
        for key, rec in json.loads((folder / 'manifest.json').read_text()).items():
            assert key not in manifest and data['source_hashes'][key] == rec['ledger_sha256']
            manifest[key] = (folder, rec)
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    paths = ball(4)
    rows = [line.split() for line in (ROOT / 'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    indexed = [TOP / 'wave_direct.tsv', TOP / 'wave_gaps.tsv', TOP / 'extend_gaps.tsv', *TOP.glob('*_hits.tsv')]
    out.mkdir(parents=True, exist_ok=False)
    for n in indices:
        report = data['reports'][n]
        target = bytes.fromhex(report['body'])
        assert body_actions(target)[0] == target
        found = {}
        origins = {}

        def offer(s, word, origin):
            assert s[24:] == target and s[:24] in ci and len(word) <= 23
            i = ci[s[:24]]
            if i not in found or (len(word), word) < (len(found[i]), found[i]):
                found[i], origins[i] = word, origin

        for row, pair, act in report['sources']:
            folder, rec = manifest[row]
            body = bytes.fromhex(rec['body'])
            raw = gzip.decompress((folder / f'{row}.txt.gz').read_bytes())
            assert sha(raw) == rec['ledger_sha256']
            lines = raw.decode().splitlines()
            assert lines[0] == 'FTO1 ' + body.hex() and len(lines) == 11521
            p, c = ACTIONS[act]
            ren = rename(p)
            back = tuple(m ^ 8 for m in reversed(pair))
            for i, (corner, text) in enumerate(zip(corners, lines[1:], strict=True)):
                w = tuple(int(ch, 16) for ch in text) if text != '-' else ()
                sol = back + w if len(w) + len(pair) <= 23 else replacement(paths, pair, w)
                if sol is None:
                    continue
                s = transform(play(corner + body, pair), p, c)
                offer(s, tuple(ren[m] for m in sol), ['family', row, i, pair, act])

        assert sorted(set(range(11520)) - found.keys()) == report['missing_indices']
        initial = len(found)
        for file in indexed:
            for line in file.read_text().splitlines():
                row, i, text = line.split()
                body = bytes.fromhex(rows[int(row)][0])
                key, acts = body_actions(body)
                if key != target:
                    continue
                w = tuple(int(ch, 16) for ch in text) if text != '-' else ()
                for p, c in acts:
                    offer(transform(corners[int(i)] + body, p, c), tuple(rename(p)[m] for m in w),
                          ['indexed', file.name, row, i])
        for line in (TOP / 'repair_words.tsv').read_text().splitlines():
            raw, text = line.split()
            s = bytes.fromhex(raw)
            key, acts = body_actions(s[24:])
            if key != target:
                continue
            w = tuple(int(ch, 16) for ch in text) if text != '-' else ()
            for p, c in acts:
                offer(transform(s, p, c), tuple(rename(p)[m] for m in w), ['repair', raw])

        for i, w in found.items():
            assert play(corners[i] + target, w) in frames
        dest = out / str(n)
        dest.mkdir()
        (dest / 'ledger.txt.gz').write_bytes(gzip.compress(
            ('FTO1 ' + target.hex() + '\n' + ''.join(
                (''.join(format(m, 'x') for m in found[i]) or '-') + '\n'
                if i in found else '?\n' for i in range(11520))).encode(), mtime=0))
        (dest / 'origins.json').write_text(json.dumps(origins, sort_keys=True) + '\n')
        print('candidate', n, 'pooled', initial, 'with existing receipts', len(found),
              'unknown', 11520 - len(found), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('screen', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('indices', type=int, nargs='+')
    args = parser.parse_args()
    main(args.screen, args.indices, args.output)
