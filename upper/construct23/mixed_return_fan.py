"""Small exact mixed-return experiment on two already certified aligned roots.

Compare u B-core A B^{<=2} with the larger u B* and u B* A baseline.
The comparison is against these two roots only, in their original frames.
"""
import argparse
from collections import Counter
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'lower/h200')]
from model import identity, solved, moves, frames, play, step, undo
from extend23 import check
from global_checker_batch_generate import entry, AF, BF
from global_checker_route import factor

BM = tuple(m for f in BF for m in (f, f+8))
SUPPORT = set(range(24, 36)) | {36+3*f+j for f in BF for j in range(3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    start = time.monotonic()
    paths = ROOT/'lower/h200/results/family-wave/mixed-aligned/receipts.tsv.paths'
    routes = {'6367b6bf', '436f6367'}
    roots = []
    for line in paths.read_text().splitlines():
        t, v, u, w, h = line.split()
        if h not in routes:
            continue
        f, x = entry(t, v)
        g, y = entry(u, w)
        assert len(x) == len(y) == 13
        assert play(play(frames[f], x), [int(c, 16) for c in h]) == play(frames[g], y)
        roots.append((h, f, x, play(frames[f], x)))
    assert len(roots) == 2

    # Reuse the physical core factorization. Its generator closure is checked
    # on every core row, including all non-edge and non-B-centre sites.
    core, arcs = factor(BM, set(identity)-SUPPORT)
    assert len(core) == 11520
    trits = []
    trit_words = []
    for ds in product(range(3), repeat=4):
        w = tuple(f + (8 if d == 2 else 0) for f, d in zip(BF, ds) if d)
        q = play(identity, w)
        p = bytes(q[i] if i in SUPPORT else i for i in identity)
        trits.append(p)
        trit_words.append(w)
    assert len(set(trits)) == 81
    trit_set = set(trits)
    restricted = [bytes(moves[m][i] if i in SUPPORT else i for i in identity) for m in BM]
    assert all(step(t, m) in trit_set for t in trits for m in restricted)
    for c, p in enumerate(core):
        for j, m in enumerate(BM):
            t = (1 if m < 8 else 2) * (3 ** (3 - BF.index(m % 8)))
            assert step(p, moves[m]) == step(core[arcs[c][j]], trits[t])

    orbits = []
    for _, _, _, root in roots:
        corners = {step(root, p)[:24]: p for p in core}
        edges = {step(root, p)[24:36]: p for p in trits}
        assert len(corners) == 11520 and len(edges) == 81
        def member(s, root=root, corners=corners, edges=edges):
            c, t = corners.get(s[:24]), edges.get(s[24:36])
            return c is not None and t is not None and step(step(root, c), t) == s
        orbits.append(member)

    bank = []
    bank_file = HERE/'multibody-results/checker-commutators/new.tsv'
    for line in bank_file.read_text().splitlines():
        p, word = line.split()
        w = tuple(int(c, 16) for c in word)
        q = bytes.fromhex(p)
        assert len(w) == 6 and play(identity, w) == q and all(q[i] == i for i in SUPPORT)
        bank.append(w)
    assert len(bank) == 48
    tails = [()] + [(m,) for m in BM] + list(product(BM, repeat=2))
    a_moves = tuple(m for f in AF for m in (f, f+8))
    found = {}
    total = 0
    baseline = 0
    outside = 0
    per_root = Counter()
    for h, frame, prefix, root in roots:
        for k, a, tail in product(bank, a_moves, tails):
            word = prefix + k + (a,) + tail
            assert len(word) <= 23
            s = play(root, k + (a,) + tail)
            total += 1
            # Undo the possible final A turn for the u B* A baseline.
            if any(member(s) or any(member(step(s, moves[m ^ 8])) for m in a_moves)
                   for member in orbits):
                baseline += 1
                continue
            outside += 1
            per_root[h] += 1
            old = found.get(s)
            if old is None or len(word) < len(old[1]):
                found[s] = (frame, word, h)
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for s, (frame, w, h) in sorted(found.items()):
        rows.append(f'{s.hex()}\t{frame}\t{"".join(format(m,"x") for m in w)}\t{h}\n')
    data = ''.join(rows).encode()
    with (args.output/'new.tsv.gz').open('wb') as f:
        with gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0) as z:
            z.write(data)
    for s, (frame, w, _) in found.items():
        assert play(frames[frame], w) == s
    for s, (frame, w, _) in list(sorted(found.items()))[::max(1, len(found)//16)]:
        assert play(frames[frame], w) == s
        assert check(s, undo(w)) in frames
    report = dict(roots=len(roots), candidates=total, baseline_candidates=baseline,
                  outside_candidates=outside, outside_by_root=dict(per_root),
                  distinct_beyond_baseline=len(found), duplicate_outside=outside-len(found),
                  receipts_sha256=hashlib.sha256(data).hexdigest(),
                  input_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (paths, bank_file)},
                  lengths=dict(sorted(Counter(len(w) for _, w, _ in found.values()).items())),
                  seconds=round(time.monotonic()-start, 3),
                  scope='Fixed-frame full states outside the two roots’ entire B orbits and their one-A extensions. Other roots, symmetry images and historical inventories are not compared.')
    (args.output/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
