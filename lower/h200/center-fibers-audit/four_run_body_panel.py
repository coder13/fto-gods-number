"""Evaluate four-run membership on two uniform legal bodies per named slice.

The native legal-product census supplies the legality of balanced center
palettes, even edge permutations and any corner row. No distance inference
is made for states outside the specified four-run language.
"""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import random
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from extend23 import check, rename
from global_checker_adaptive_four_run import solve
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv
from global_checker_route import A, B, End
from model import parity, rotations, solved, step, play, undo

SEED = 20270103
PER_SLICE = 2


def manifest():
    path = HERE.parent/'results/global-checker-guard-selected-slices.json'
    raw = path.read_bytes()
    selected = [(r['side'], bytes.fromhex(o['representative']))
                for r in json.loads(raw)['rows'] for o in r['color_orbits']]
    assert len(set(selected)) == len(selected) == 24
    rng = random.Random(SEED)
    bodies = []
    for sid, (side, palette) in enumerate(selected):
        opposite = S[1-side]
        colors = [solved[i] for i in opposite]
        assert sorted(Counter(colors).values()) == [3]*4
        for sample in range(PER_SLICE):
            rng.shuffle(colors)
            edges = list(range(24, 36))
            while True:
                rng.shuffle(edges)
                if parity(edges) == 0:
                    break
            body = bytearray(solved)
            body[24:36] = bytes(edges)
            for i, c in zip(S[side], palette): body[i] = c
            for i, c in zip(opposite, colors): body[i] = c
            bodies.append(dict(slice=sid, sample=sample, side=side, body=bytes(body[24:]).hex()))
    assert len({row['body'] for row in bodies}) == len(bodies)
    return dict(seed=SEED, per_slice=PER_SLICE, manifest_sha256=sha256(raw).hexdigest(), bodies=bodies)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--prepare', action='store_true')
    p.add_argument('--output', type=Path)
    p.add_argument('--witnesses', type=Path)
    args = p.parse_args()
    expected = manifest()
    if args.prepare:
        with args.manifest.open('x') as f: json.dump(expected, f, indent=2); f.write('\n')
        return
    assert json.loads(args.manifest.read_text()) == expected, 'predeclared manifest changed'
    assert args.output and args.witnesses
    assert not args.output.exists() and not args.witnesses.exists(), 'refuse overwrite'
    start = time.monotonic()
    a, b = End(A), End(B)
    setup = time.monotonic() - start
    ris = [(r, inv(r)) for r in rotations]
    corner_states = sorted(step(solved, p)[:24] for p in a.core)
    assert len(set(corner_states)) == 11520
    rows, ledger = [], []
    for row in expected['bodies']:
        begin = time.monotonic()
        target = solved[:24] + bytes.fromhex(row['body'])
        best = {}
        stages = []
        for side, (left, right) in enumerate(((a,b), (b,a))):
            hits, counts = solve(target, left, right, side, ris, 23)
            stages.append(dict(counts, covered=len(hits)))
            for ix, (cost, path) in hits.items():
                if ix not in best or cost < best[ix][0]: best[ix] = (cost, side, path)
        scan = time.monotonic() - begin
        for ix, (cost, side, path) in sorted(best.items()):
            c,i,d,j,e,k,f,l,rr = path
            left,right = ((a,b),(b,a))[side]
            word = left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)+right.path(81*f+l)
            state = corner_states[ix] + target[24:]
            assert len(word) == cost and step(play(solved, word), rotations[rr]) == state
            solution = rename(rotations[rr], undo(word))
            check(state, solution, 23)
            ledger.append(f"{row['slice']}\t{row['sample']}\t{ix}\t{cost}\t"+
                          ''.join(format(m,'x') for m in solution)+'\n')
        hist = Counter(v[0] for v in best.values())
        rows.append(dict(slice=row['slice'], sample=row['sample'], covered21=sum(n for c,n in hist.items() if c<=21),
                         covered23=len(best), stages23=stages, cost_histogram=dict(sorted(hist.items())),
                         scan_seconds=round(scan, 4), total_seconds=round(time.monotonic()-begin, 4)))
    raw = ''.join(ledger).encode()
    args.witnesses.write_bytes(gzip.compress(raw, mtime=0))
    out = dict(manifest_sha256=sha256(args.manifest.read_bytes()).hexdigest(),
        seed=SEED, bodies=len(rows), corners_per_body=11520, setup_seconds=round(setup, 4),
        total_seconds=round(time.monotonic()-start, 4),
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, # macOS bytes
        covered21=sum(r['covered21'] for r in rows), covered23=len(ledger),
        ledger_sha256=sha256(raw).hexdigest(), rows=rows,
        scope='Exact membership in the two alternating four-run languages for the '
              'predeclared native legal-product body panel. Costs are shortest run '
              'prices. Every retained solution is dual-replayed. No extrapolation '
              'to full slices or unrestricted distances.')
    args.output.write_text(json.dumps(out, indent=2)+'\n')


if __name__ == '__main__':
    main()
