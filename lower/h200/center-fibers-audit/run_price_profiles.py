"""Representation counts by sorted shortest nonempty checkerboard-run prices."""
from collections import Counter
from itertools import combinations_with_replacement
from math import factorial, prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'results/global-checker-run-capacity.json'


def profiles(h, runs, budget):
    rows = []
    for prices in combinations_with_replacement(sorted(h), runs):
        if sum(prices) > budget:
            continue
        orders = factorial(runs) // prod(factorial(n) for n in Counter(prices).values())
        count = 24 * orders * prod(h[p] for p in prices)
        rows.append((count, prices))
    rows.sort(reverse=True)
    # Independent ordered convolution check.
    dp = {0: 1}
    for _ in range(runs):
        nxt = Counter()
        for d, n in dp.items():
            for p, m in h.items():
                if d + p <= budget:
                    nxt[d + p] += n * m
        dp = nxt
    assert sum(c for c, _ in rows) == 24 * sum(dp.values())
    total = sum(c for c, _ in rows)
    return dict(runs=runs, budget=budget, profiles=len(rows),
                representations=total,
                top10_percent=round(100 * sum(c for c, _ in rows[:10]) / total, 6),
                top10=[dict(prices=p, count=c, percent=round(100*c/total, 6))
                       for c, p in rows[:10]])


def main():
    h = {int(k): v for k, v in json.loads(SOURCE.read_text())['histogram'].items() if int(k)}
    print(json.dumps(dict(scope='Exactly k nonempty runs, both starts and 12 frames. '
        'Counts representations, including duplicates, not distinct states or success probabilities.',
        rows=[profiles(h,k,d) for k,d in [(6,23),(7,21),(8,21)]]), indent=2))


if __name__ == '__main__':
    main()
