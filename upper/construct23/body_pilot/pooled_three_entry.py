"""Bounded three-turn pooled-offer pilot on hash-selected certified parents."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(TOP), str(TOP / 'residual23'), str(ROOT / 'lower/h200')]
from model import corner_tree, identity, moves, play, step
from neighbor_seeds import ACTIONS
from neighbor_transfer import ball, body_image
from finalize import body_actions
from two_entry_screen import replacement
from wave_neighbor_cover import bundles


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(stage, output, previous, parents, limit):
    tick = time.monotonic()
    output.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for folder in bundles(stage):
        for row, rec in json.loads((folder / 'manifest.json').read_text()).items():
            manifest[row] = (folder, rec)
    assert len(manifest) == stage
    excluded = {body_actions(bytes.fromhex(rec['body']))[0] for _, rec in manifest.values()}
    for file in ('global-return-completed.tsv', 'family-wave/seams-additional.txt'):
        excluded.update(body_actions(bytes.fromhex(l.split()[0]))[0]
                        for l in (ROOT / 'lower/h200/results' / file).read_text().splitlines())
    local = json.loads((TOP / 'residual23/local-bundle-manifest.json').read_text())
    excluded.update(body_actions(bytes.fromhex(rec['body']))[0] for rec in local.values())
    prior = {bytes.fromhex(r['body']) for r in json.loads(previous.read_text())['reports']}
    chosen = sorted(manifest, key=lambda r: sha(b'three-entry-pilot-v1:' +
                    bytes.fromhex(manifest[r][1]['body'])))[:parents]
    plan = dict(stage=stage, parents=chosen, limit=limit, previous_sha256=sha(previous.read_bytes()),
                source_hashes={r: manifest[r][1]['ledger_sha256'] for r in chosen},
                selection='Lowest SHA256 of tagged body bytes, before inspecting words.')
    (output / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    paths = ball(4)
    triples = [(a, b, c) for a in range(16) for b in range(16) for c in range(16)
               if a % 8 != b % 8 and b % 8 != c % 8]
    corners = sorted(corner_tree())
    ci = {c: i for i, c in enumerate(corners)}
    offers = defaultdict(list)
    passing = tested = 0
    for row in chosen:
        folder, rec = manifest[row]
        body = bytes.fromhex(rec['body'])
        raw = gzip.decompress((folder / f'{row}.txt.gz').read_bytes())
        assert sha(raw) == rec['ledger_sha256']
        lines = raw.decode().splitlines()
        assert lines[0] == 'FTO1 ' + body.hex() and len(lines) == 11521
        words = [tuple(int(c, 16) for c in w) if w != '-' else () for w in lines[1:]]
        freq = Counter(w for w in words if len(w) > 20)
        order = sorted(freq, key=lambda w: (-len(w), w))
        for triple in triples:
            tested += 1
            bad = set()
            n = 0
            for w in order:
                if replacement(paths, triple, w) is None:
                    bad.add(w)
                    n += freq[w]
                    if n > limit:
                        break
            if n > limit:
                continue
            passing += 1
            moved = play(bytes(24) + body, triple)[24:]
            images = [body_image(moved, p, c) for p, c in ACTIONS]
            key = min(images)
            if key in excluded:
                continue
            for act, (image, (p, c)) in enumerate(zip(images, ACTIONS)):
                if image != key:
                    continue
                missing = frozenset(ci[bytes(c[play(corner + body, triple)[j]] for j in p[:24])]
                                    for corner, w in zip(corners, words) if w in bad)
                assert len(missing) == n
                offers[key].append((missing, row, triple, act))
    reports = []
    for body, routes in offers.items():
        residual = set(range(11520))
        used = []
        routes.sort(key=lambda x: (len(x[0]), x[1], x[2], x[3]))
        while residual:
            route = min(routes, key=lambda x: len(residual & x[0]))
            nxt = residual & route[0]
            if len(nxt) == len(residual):
                break
            residual = nxt
            used.append((route[1], route[2], route[3]))
        reports.append(dict(body=body.hex(), union_missing=len(residual),
                            missing_indices=sorted(residual), sources=used,
                            present_in_two_entry_screen=body in prior))
    reports.sort(key=lambda r: (r['union_missing'], r['body']))
    result = dict(stage=stage, tested=tested, passing=passing, reports=reports,
                  seconds=round(time.monotonic() - tick, 3),
                  scope='Eight-parent positive-only pilot. Missing is unknown, not a distance exclusion.')
    (output / 'screen.json').write_text(json.dumps(result, indent=2) + '\n')
    print('tested', tested, 'candidates', len(reports), 'complete',
          sum(not r['union_missing'] for r in reports), 'new vs two-entry',
          sum(not r['present_in_two_entry_screen'] for r in reports),
          'seconds', result['seconds'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--stage', type=int, required=True)
    parser.add_argument('--previous', type=Path, required=True)
    parser.add_argument('--parents', type=int, default=8)
    parser.add_argument('--limit', type=int, default=64)
    args = parser.parse_args()
    main(args.stage, args.output.resolve(), args.previous, args.parents, args.limit)
