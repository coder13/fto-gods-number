"""Bound arbitrary charged extensions of the slice-six fixed-trit family.

The projection DP counts words, not distinct full states. It therefore gives
an upper bound even when words, source states or symmetry images collide.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from operator import itemgetter
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from extend23 import check
from global_checker_guard_slice_seeds import S
from global_checker_route import B, End
from model import frames, group_actions, moves, play, solved, step, tables, undo

HEAD, TAIL, TRIT = [8, 10, 5, 8], [9], 4


def main():
    start = time.monotonic()
    manifest = HERE.parent/'results/global-checker-guard-selected-slices.json'
    raw = manifest.read_bytes()
    rows = json.loads(raw)['rows']
    selected = [(r['side'], bytes.fromhex(o['representative']))
                for r in rows for o in r['color_orbits']]
    assert len(selected) == len(set(selected)) == 24
    assert all(side == 0 for side, _ in selected)
    sites = S[0]
    palette = sorted({solved[i] for i in sites})
    assert len(palette) == 4
    colors = {v: i for i, v in enumerate(palette)}

    @lru_cache(None)
    def code(v):
        assert Counter(v) == Counter({c: 3 for c in palette})
        return sum(colors[c] << (2*i) for i, c in enumerate(v))

    targets = [code(v) for _, v in selected]
    assert len(set(targets)) == 24
    ix = {v: i for i, v in enumerate(sites)}
    permutations = [[ix[m[i]] for i in sites] for m in moves]
    assert all(sorted(p) == list(range(12)) for p in permutations)
    # This checks the paired actions' goal and move conjugation in the model.
    tables()
    sym = group_actions()
    assert len(sym) == 576
    gets = [(itemgetter(*(p[i] for i in sites)), c + bytes(196)) for p, c in sym]
    end = End(B)
    base = play(frames[1], HEAD)
    histogram = Counter()
    rng = random.Random(6321)
    controls = set(rng.sample(range(11520), 16))
    costs = Counter()
    for c, core in enumerate(end.core):
        x = play(step(step(base, core), end.trit[TRIT]), TAIL)
        path = end.path(81*c+TRIT)
        cost = len(HEAD) + len(path) + len(TAIL)
        assert play(frames[1], HEAD + path + TAIL) == x
        if c in controls:
            check(x, undo(TAIL) + undo(path) + undo(HEAD), cost)
        costs[cost] += 576
        remaining = 21-cost
        assert 0 <= remaining <= 15
        for get, recolor in gets:
            histogram[code(bytes(get(x)).translate(recolor)), remaining] += 1
    assert sum(histogram.values()) == 11520*576
    lines = [' '.join(str(i) for p in permutations for i in p),
             str(len(targets)) + ' ' + ' '.join(map(str, targets)),
             str(len(histogram))]
    lines.extend(f'{p} {d} {n}' for (p, d), n in sorted(histogram.items()))
    with tempfile.TemporaryDirectory() as td:
        exe = str(Path(td)/'capacity')
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE/'seed_extension_capacity.cpp'),
                        '-o', exe], check=True)
        output = subprocess.check_output([exe], input='\n'.join(lines)+'\n', text=True)
    parts = output.splitlines()
    by_remaining = [int(v) for v in json.loads(parts[0])]
    total = int(parts[1])
    assert sum(by_remaining) == total
    slice_size = 1019744590233600000
    print(json.dumps(dict(manifest_sha256=sha256(raw).hexdigest(),
        source_states_with_multiplicity=sum(histogram.values()),
        source_costs=dict(sorted(costs.items())),
        source_projection_budget_keys=len(histogram), target_slices=24,
        target_hitting_words_by_remaining_budget={str(i): str(v) for i, v in enumerate(by_remaining)},
        upper_bound=str(total), selected_union_size=str(24*slice_size),
        fraction_upper=total/(24*slice_size),
        single_slice_fraction_upper=min(1, total/slice_size), physical_controls=len(controls),
        seconds=round(time.monotonic()-start, 3),
        scope='Upper bound for the 5+d charged slice-six sources, their 576 paired '
              'images and arbitrary continuations within 21 turns into the 24 named '
              'slices. Counts words with multiplicity. Conditional on the native '
              'model and legal-product slice size; no global distance exclusion.'), indent=2))


if __name__ == '__main__':
    main()
