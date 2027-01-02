"""Upper bound long-head/cheap-tail routes on each named selected slice.

The last two runs are constrained by the named center palette. Earlier
alternating runs are counted with their full labelled price histograms.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import monotonic
import json

from global_checker_cells import HIST
from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, proj
from global_checker_route import A, B, End
from model import moves

POP = 1_019_744_590_233_600_000


def stabilizer_counter(perms):
    """Count permutations preserving each of the four named triples."""
    masks = {t: 0 for t in combinations(range(12), 3)}
    for j, p in enumerate(perms):
        bit = 1 << j
        for a, b, c in masks:
            if {p[a], p[b], p[c]} == {a, b, c}:
                masks[a, b, c] |= bit

    @lru_cache(None)
    def count(palette):
        blocks = [tuple(i for i, x in enumerate(palette) if x == v) for v in set(palette)]
        assert sorted(map(len, blocks)) == [3] * 4
        mask = (1 << len(perms)) - 1
        for block in blocks:
            mask &= masks[block]
        return mask.bit_count()
    return count


def main():
    start = monotonic()
    ends = [End(A), End(B)]
    sites = S[0]
    core = [proj(p, sites) for p in ends[0].core]
    trit = [proj(p, sites) for p in ends[1].trit]
    ident = bytes(range(12))
    assert len(set(core)) == 11520 and len(set(trit)) == 81
    assert all(proj(p, sites) == ident for p in ends[0].trit + ends[1].core)
    core_stab, trit_stab = stabilizer_counter(core), stabilizer_counter(trit)

    # For a fixed input and output palette, the possible projected actions
    # form either the empty set or a coset of the output stabilizer.
    # B's core fixes these sites; A's trit fixes them.
    price_counts = []
    for end in ends:
        by_trit = [Counter(end.depth[81*c+t] for c in range(11520)) for t in range(81)]
        price_counts.append({(lo, hi): [sum(h[d] for d in range(lo, hi+1)) for h in by_trit]
                             for lo in range(1, 12) for hi in range(lo, 12)})

    @lru_cache(None)
    def previous_cap(previous, stab, lo, hi):
        lo, hi = max(1, lo), min(11, hi)
        if lo > hi:
            return 0
        per_trit = price_counts[previous][lo, hi]
        if previous == 0:
            # At most `stab` cores for each trit, regardless of input.
            return sum(min(stab, n) for n in per_trit)
        # At most `stab` trits, with all their cores available.
        return sum(sorted(per_trit, reverse=True)[:stab])

    # The final action is fixed explicitly, with its exact internal price.
    # Use the requested side's own generators, including all actions at d<=2.
    tails = []
    for side, end in enumerate(ends):
        entries = []
        for c in range(11520):
            for t in range(81):
                d = end.depth[81*c+t]
                if 1 <= d <= 2:
                    from global_checker_interleaved_fiber import mul
                    p = mul(end.core[c], end.trit[t])
                    entries.append((d, proj(inv(p), sites)))
        assert Counter(d for d, _ in entries) == {1: 8, 2: 48}
        tails.append(entries)

    plan = json.loads((ROOT / 'results/global-checker-guard-selected-slices.json').read_text())
    targets = [(r['side'], bytes.fromhex(o['representative']))
               for r in plan['rows'] for o in r['color_orbits']]
    assert len(targets) == 24 and all(s == 0 for s, _ in targets)
    # Polynomial H^j, where H is the histogram of nonidentity run prices.
    powers = [[1] + [0] * 23]
    for _ in range(21):
        v = powers[-1]
        powers.append([sum(v[d-i] * HIST[i] for i in range(1, min(d, 11)+1))
                       for d in range(24)])

    rows = []
    for rid, (_, target) in enumerate(targets):
        # Final A => previous B, whose active core is invisible here.
        # Final B => previous A, whose trit is invisible here.
        options = []
        for final in (0, 1):
            for price, inverse in tails[final]:
                pulled = act(target, inverse)
                stab = trit_stab(pulled) if final == 0 else core_stab(pulled)
                options.append((price, 1-final, stab))
        for budget in (21, 23):
            for tail_cap in (1, 2):
                cumulative = 0
                for k in range(2, budget+1):
                    n = 0
                    for e, prev, stab in options:
                        if e > tail_cap:
                            continue
                        for d, multiplicity in enumerate(powers[k-2]):
                            if multiplicity and d <= budget-e:
                                n += multiplicity * previous_cap(prev, stab, 17-d, budget-e-d)
                    # Each order corresponds to one final side, all 12 frames.
                    cumulative += 12*n
                    rows.append(dict(slice=rid, budget=budget, tail_cap=tail_cap,
                                     max_runs=k, upper=cumulative))
    result = dict(slice_population=POP, rows=rows, seconds=round(monotonic()-start, 3),
                  scope='Upper bound on tuples with head price >=17, final run '
                        'price <=tail_cap, and at most max_runs alternating runs. '
                        'All 12 frames, both orders. Per slice fixes one named '
                        'center palette. Earlier runs have exact price histograms. '
                        'Stabilizer cosets bound the penultimate run; tuples '
                        'may collide. Native subgroup and census premises.')
    (ROOT / 'results/global-checker-long-head-slice-bound.json').write_text(json.dumps(result, indent=2)+'\n')
    for budget in (21, 23):
        for cap in (1, 2):
            for k in (4, 6, 8, 10):
                v = [r['upper'] for r in rows if r['budget']==budget and r['tail_cap']==cap
                     and r['max_runs']==k]
                print(budget, cap, k, round(100*min(v)/POP, 6), round(100*max(v)/POP, 6))
    print('seconds', result['seconds'])


if __name__ == '__main__':
    main()
