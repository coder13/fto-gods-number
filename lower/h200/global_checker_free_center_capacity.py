"""Bound a fixed-trit template using one free active center transporter.

A template fixes the frame, starting board and locations of free trits.
All run prices are shortest subgroup costs and may vary up to total 21.
This is a native upper bound, not a solver or a coverage certificate.
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations_with_replacement
from pathlib import Path
import json
from global_checker_route import A, B, End

ROOT = Path(__file__).resolve().parent
DEG = 21
ONE = (1,) + (0,) * DEG

def mul(a, b):
    return tuple(sum(a[c-d] * b[d] for d in range(min(c, len(b)-1)+1)
                     if c-d < len(a)) for c in range(DEG+1))

def product(polys):
    p = ONE
    for q in polys:
        p = mul(p, q)
    return p

def trit_prices(end):
    counts = Counter((r % 81, d) for r, d in enumerate(end.depth))
    return sorted(tuple(counts[t, d] if d else 0 for d in range(12))
                  for t in range(81))

def main():
    source = ROOT / 'results/global-checker-schedule-capacity.json'
    coarse = ROOT / 'results/global-checker-budget-flexible-trits.json'
    sched = json.loads(source.read_text())
    old = json.loads(coarse.read_text())
    assert sched['maximum_center_stabilizers'] == [18, 18]
    ends = [End(A), End(B)]
    a, b = map(trit_prices, ends)
    assert a == b
    types = sorted(set(a))
    h = tuple(sum(t[d] for t in a) for d in range(12))
    # Choose a free run whose core acts on the selected center side.
    # At fixed trit, all other actions fix the required input/output
    # coloring for this core. Its transporter has size at most 18.
    q = tuple(sum(min(18, t[d]) for t in a) for d in range(12))
    # k=8 has four runs on each board. Five free positions guarantee
    # one free active run, which is counted with q. The other four free
    # runs use h; the three fixed trits are maximized over price types.
    base = product([h]*4 + [q])
    k8 = max(sum(product([base, *fixed]))
             for fixed in combinations_with_replacement(types, 3))
    # At k=9 a free active run is not guaranteed. Ignore centers.
    k9 = max(sum(product([*([h]*5), *fixed]))
             for fixed in combinations_with_replacement(types, 4))
    # At k>=10 use the existing unrestricted price-wise maximum.
    later = max(r['states_upper'] for r in old['rows']
                if r['free_trits'] == 5 and r['runs'] >= 10)
    upper = max(k8, k9, later)
    n = old['slice_population']
    hard = old['minimum_hard_region']
    assert k8 == 771134264190323712
    assert k9 == 174059054347076608
    assert upper < n-1
    out = {
        'source_sha256': {p.name: sha256(p.read_bytes()).hexdigest()
                          for p in (source, coarse)},
        'budget': 21, 'free_trits_at_most': 5, 'runs_at_least': 8,
        'center_stabilizer_upper': 18, 'distinct_trit_price_types': len(types),
        'free_polynomial': h, 'constrained_free_polynomial': q,
        'k8_upper': k8, 'k9_upper': k9, 'k10_to_21_upper': later,
        'template_upper': upper, 'slice_population': n,
        'minimum_uncovered_in_slice_minus_B03': n-1-upper,
        'minimum_hard_region': hard,
        'necessary_templates_for_full_slice_minus_B03': (n-1+upper-1)//upper,
        'scope': 'One frame, starting board, at most five free trit positions, '
                 'all remaining trits fixed, at least eight nonempty runs, '
                 'total shortest subgroup price at most 21. The selected '
                 'center palette is fixed after designated-side transport. '
                 'Upper bounds count action tuples, not distinct solutions. '
                 'No new coverage or unrestricted exclusion.'
    }
    (ROOT / 'results/global-checker-free-center-capacity.json').write_text(
        json.dumps(out, indent=2) + '\n')
    print({k: out[k] for k in ('k8_upper', 'k9_upper', 'k10_to_21_upper',
                               'minimum_uncovered_in_slice_minus_B03')})

if __name__ == '__main__':
    main()
