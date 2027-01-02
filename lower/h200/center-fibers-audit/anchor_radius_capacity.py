"""Optimistic coverage of all short anchors with a priced A-middle-B route."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import proj
from global_checker_route import A, B, End
from model import allow, frames, moves, step


def main():
    started = monotonic()
    left, right = End(A), End(B)
    sites = S[0]
    assert len({proj(p, sites) for p in left.trit}) == 1
    assert len({proj(p, sites) for p in right.core}) == 1
    core = [proj(p, sites) for p in left.core]
    triples = {t: 0 for t in combinations(range(12), 3)}
    for i, p in enumerate(core):
        bit = 1 << i
        for t in triples:
            if all(p[j] in t for j in t):
                triples[t] |= bit

    def stabilizer(x):
        palette = bytes(x[i] for i in sites)
        blocks = [tuple(i for i, c in enumerate(palette) if c == color)
                  for color in set(palette)]
        assert sorted(map(len, blocks)) == [3] * 4
        mask = (1 << len(core)) - 1
        for block in blocks:
            mask &= triples[block]
        return mask.bit_count()

    # A full-state breadth-first search deduplicates anchors across words and
    # frames. Every word has an equivalent locally normalized representative.
    depth = {f: 0 for f in frames}
    layer = list(depth)
    hist = Counter((0, stabilizer(x)) for x in layer)
    for d in range(1, 5):
        following = []
        for x in layer:
            for m in moves:
                y = step(x, m)
                if y not in depth:
                    depth[y] = d
                    following.append(y)
        hist.update((d, stabilizer(x)) for x in following)
        layer = following
    # A core stabilizer multiplies the maximum count for one reachable
    # palette. The largest core price histogram bounds every possible match.
    lh = {tuple(sorted(Counter(left.depth[81*c+t] for t in range(81)).items()))
          for c in range(11520)}
    rh = [Counter(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    def capacity(budget):
        if budget < 0:
            return 0
        return sum(max(sum(n * sum(v for e, v in rh[t].items() if e <= budget-d)
                               for d, n in h) for h in lh) for t in range(81))
    caps = [capacity(b) for b in range(24)]
    words = [1]
    last = [1] * 16
    for d in range(1, 24):
        words.append(sum(last))
        last = [sum(last[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
    old = json.loads((HERE.parent / 'results/global-checker-long-middle-bound.json').read_text())
    old_hist = {f'{c}_{k}': n for (c, k), n in hist.items() if c <= 2}
    assert old_hist == old['short_anchor_union']['anchor_cost_stabilizer_histogram']
    assert words == old['normalized_word_counts'][:24]
    full = 369600 * 11520 * 239500800
    rows = []
    for radius in range(5):
        budgets = {}
        for total in (21, 23):
            def upper(middle):
                return sum(n*k*sum(words[d] * caps[total-c-d]
                                   for d in range(min(middle, total-c)+1))
                           for (c, k), n in hist.items() if c <= radius and c <= total)
            bounds = [upper(d) for d in range(total+1)]
            if radius == 2:
                assert bounds[5] == old['short_anchor_union']['limits'][str(total)]['states_upper']
            budgets[str(total)] = dict(upper_at_middle5=str(bounds[5]),
                fraction_at_middle5=bounds[5]/full,
                first_middle_for_full=next((d for d, n in enumerate(bounds) if n >= full), None),
                optimistic_upper_by_middle=[str(n) for n in bounds])
        rows.append(dict(radius=radius, anchors=sum(n for (c,k),n in hist.items() if c<=radius),
                         budgets=budgets))
    print(json.dumps(dict(scope='All distinct full-state anchors within four turns of any goal, '
        'A-middle-B order. Counts are optimistic tuple bounds per named slice. All normalized '
        'middle words are included, with core stabilizer multiplicity and maximum compatible '
        'price histograms. No collision discount or target reachability discount.',
        full_slice=str(full), anchor_cost_stabilizer_histogram={f'{c}_{k}': n
            for (c,k),n in sorted(hist.items())}, radii=rows,
        seconds=round(monotonic()-started,3)), indent=2))


if __name__ == '__main__':
    main()
