"""Upper bound for p H_first u H_second with |p|+|u| <= D.

Both subgroup actions are charged their exact labelled shortest prices.
Only projected tuples are counted. See global-checker-segment-supply.md.
"""
from pathlib import Path
from time import monotonic
import json
import subprocess
import tempfile

from global_checker_segment_supply import ROOT, prepare, End, A, B

CAP = 9


def main():
    start = monotonic()
    previous = json.loads((ROOT / 'results/global-checker-segment-supply.json').read_text())
    old = {(r['side'], r['prefix'], r['seam'], r['budget']): r['upper']
           for r in previous['exact']}
    rows = []
    with tempfile.TemporaryDirectory(prefix='fto-shared-charge-') as td:
        exe = str(Path(td) / 'count')
        subprocess.run(['c++', '-O3', '-std=c++17', '-DSEGMENT_SEAM_MAX=9',
                        '-DSEGMENT_PREFIX_MAX=9', str(ROOT / 'global_checker_segment_supply.cpp'),
                        '-o', exe], check=True, timeout=30)
        for side in (0, 1):
            data, _ = prepare(side, [End(A), End(B)])
            raw = subprocess.run([exe], input=data, text=True, capture_output=True,
                                 check=True, timeout=90).stdout
            counts = {}
            for line in raw.splitlines():
                first, p, u, budget, count = map(int, line.split())
                counts[first, p, u, budget] = count
            for (s, p, u, budget), expected in old.items():
                if s == side:
                    assert 12 * sum(counts[first, p, u, budget] for first in (0, 1)) == expected
            for p in range(CAP + 1):
                for u in (0, *range(2, CAP + 1)):
                    if p + u > CAP:
                        continue
                    for budget in (21, 23):
                        upper = 12 * sum(counts[first, p, u, budget] for first in (0, 1))
                        rows.append(dict(side=side, prefix=p, seam=u,
                                         budget=budget, upper=upper))
    pop = previous['selected_population']
    original = previous['original_population']
    bounds = []
    for budget in (21, 23):
        for cap in range(CAP + 1):
            upper = sum(r['upper'] for r in rows if r['budget'] == budget
                        and r['prefix'] + r['seam'] <= cap)
            lower = (max(0, pop - upper) + 575) // 576
            bounds.append(dict(budget=budget, shared_cap=cap, tuple_upper=upper,
                               selected_fraction_upper=min(1, upper / pop),
                               original_missing_lower=lower,
                               original_missing_fraction_lower=lower / original))
    result = dict(selected_population=pop, original_population=original,
                  exact=rows, bounds=bounds, seconds=round(monotonic() - start, 3),
                  scope='Upper counts of projected tuples for p H_first u H_second, '
                        'both orders and all frames, |p|+|u|<=D. Not a distance lower bound.')
    (ROOT / 'results/global-checker-shared-charge.json').write_text(json.dumps(result, indent=2) + '\n')
    for r in bounds:
        if r['shared_cap'] >= 7:
            print(r['budget'], r['shared_cap'], 'selected upper',
                  round(100 * r['selected_fraction_upper'], 6), '%; original holes >=',
                  round(100 * r['original_missing_fraction_lower'], 6), '%')
    print('seconds', result['seconds'])


if __name__ == '__main__':
    main()
