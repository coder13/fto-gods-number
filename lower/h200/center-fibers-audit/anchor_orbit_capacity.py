"""Filter short-anchor route capacity by exact left-core palette orbits."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv, proj
from global_checker_route import A, B, End
from model import allow, frames, moves, solved, step


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--middle', type=int, choices=(5, 6), default=5)
    args = parser.parse_args()
    started = monotonic()
    left, right = End(A), End(B)
    sites = S[0]
    colors = sorted({solved[i] for i in sites})
    assert len(colors) == 4
    def code(row):
        assert sorted(Counter(row).values()) == [3] * 4
        return sum(colors.index(c) << (2*i) for i, c in enumerate(row))
    def perm(p):
        return ' '.join(map(str, p))
    generators = [proj(moves[m], sites) for f in A for m in (f, f+8)]
    for f in A:
        for m in (f, f+8):
            assert proj(moves[m], sites) in {proj(p, sites) for p in left.core}
    manifest = json.loads((HERE.parent/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [(r['side'], bytes.fromhex(o['representative']))
               for r in manifest['rows'] for o in r['color_orbits']]
    assert len(targets) == 24 and all(s == 0 for s, _ in targets)
    depth = {f: 0 for f in frames}
    layer = list(depth)
    for d in range(1, 5):
        following = []
        for x in layer:
            for m in moves:
                y = step(x, m)
                if y not in depth:
                    depth[y] = d
                    following.append(y)
        layer = following
    anchors = Counter((d, code(bytes(x[i] for i in sites))) for x, d in depth.items())
    lh = {tuple(sorted(Counter(left.depth[81*c+t] for t in range(81)).items()))
          for c in range(11520)}
    rh = [Counter(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    caps = [[max(sum(n * sum(v for e, v in rh[t].items() if e <= b-d)
                      for d, n in h) for h in lh) for b in range(24)] for t in range(81)]
    lines = generators + [proj(m, sites) for m in moves]
    lines += [inv(proj(p, sites)) for p in right.trit]
    text = [str(args.middle)] + [perm(p) for p in lines]
    text += [' '.join(map(str, allow)), str(len(targets))]
    text += [str(code(z)) for _, z in targets]
    text += [str(len(anchors))]
    text += [f'{d} {c} {n}' for (d, c), n in sorted(anchors.items())]
    text += [perm(row) for row in caps]
    with tempfile.TemporaryDirectory(prefix='fto-anchor-orbit-') as tmp:
        exe = Path(tmp)/'count'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE/'anchor_orbit_capacity.cpp'),
                        '-o', str(exe)], check=True)
        run = subprocess.run([str(exe)], input='\n'.join(text)+'\n',
                             text=True, capture_output=True, check=True)
    output = run.stdout.splitlines()
    no = int(output[0].split()[1])
    values = {}
    hist = {}
    word_counts = json.loads((HERE.parent/'results/global-checker-long-middle-bound.json').read_text())['normalized_word_counts']
    for line in output[1:]:
        parts = line.split()
        if parts[0] == 'hist':
            _, cost, stab, count = parts
            hist[f'{cost}_{stab}'] = int(count)
        elif parts[0] == 'words':
            _, r, d, t, count = parts
            assert int(count) == word_counts[int(d)]
        else:
            r, radius, total, middle, upper = map(int, parts)
            values[r, radius, total, middle] = upper
    assert hist == json.loads((HERE/'anchor-radius-capacity.json').read_text())['anchor_cost_stabilizer_histogram']
    pop = 369600 * 11520 * 239500800
    old = json.loads((HERE/'anchor-radius-capacity.json').read_text())
    rows = []
    for r in range(24):
        radii = {}
        for radius in range(5):
            budgets = {}
            for total in (21, 23):
                bounds = [values[r, radius, total, d] for d in range(args.middle + 1)]
                assert bounds == sorted(bounds)
                loose = int(old['radii'][radius]['budgets'][str(total)]['upper_at_middle5'])
                assert bounds[5] <= loose
                budgets[str(total)] = dict(upper_by_middle=[str(x) for x in bounds],
                                            fraction_at_middle5=bounds[5]/pop)
            radii[str(radius)] = budgets
        rows.append(dict(slice=r, target=targets[r][1].hex(), radii=radii))
    print(json.dumps(dict(scope='Upper bound for all anchors within four turns, '
        'A-middle-B with middle ≤5. Filters each middle/right-trit pair by exact '
        'left-core orbit of the required palette. Counts stabilizer multiplicity '
        'and maximal compatible price histograms; overlaps remain counted.',
        full_slice=str(pop), palette_orbits=no, max_middle=args.middle, slices=rows,
        seconds=round(monotonic()-started,3)), indent=2))


if __name__ == '__main__':
    main()
