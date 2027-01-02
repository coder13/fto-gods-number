"""Upper-bound shortest-word run tuples with disjoint canonical triples."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import json
from priced_corner_gate import BOARDS, board_prices, POP

HERE = Path(__file__).resolve().parent
BUDGET = 23


def conv(a, b):
    out = Counter()
    for i, x in a.items():
        for j, y in b.items():
            if i+j <= BUDGET:
                out[i+j] += x*y
    return out


def main():
    assert __debug__
    hist = []
    for board in BOARDS:
        by_trit, _ = board_prices(board)
        hist.append(Counter({d: sum(row[d] for row in by_trit)
                             for d in range(1, BUDGET+1)}))
    assert hist[0] == hist[1]
    h = hist[0]
    priced = json.loads((HERE / 'priced-triples.json').read_text())
    canonical = Counter({int(d): n for d, n in priced['canonical_by_cost'].items()})
    check = Counter()
    for row in priced['middle_orbits']:
        for d, n in row['canonical_by_cost'].items():
            check[int(d)] += row['orbit_size'] * n
    assert canonical == check
    qualified = Counter()
    for a, na in h.items():
        for b, nb in h.items():
            for c, nc in h.items():
                if b <= 2 and a+c <= 5:
                    qualified[a+b+c] += na*nb*nc
    assert sum(qualified.values()) == priced['raw_per_orientation']
    # Leave nonqualifying triples unrestricted. A qualifying triple in a
    # shortest/fewest-runs/lex-minimal word has the canonical representative.
    raw3 = conv(conv(h, h), h)
    allowed3 = raw3.copy()
    for d, n in qualified.items():
        allowed3[d] -= n
    allowed3.update(canonical)
    assert all(0 <= allowed3[d] <= raw3[d] for d in raw3)
    rows = []
    for runs in range(8, 12):
        raw, kept = Counter({0: 1}), Counter({0: 1})
        for _ in range(runs):
            raw = conv(raw, h)
        # Tile the run sequence with disjoint triples and remaining singles.
        for _ in range(runs//3):
            kept = conv(kept, allowed3)
        for _ in range(runs%3):
            kept = conv(kept, h)
        r, k = sum(raw.values()), sum(kept.values())
        rows.append(dict(runs=runs, raw_tuples_per_orientation=str(r),
                         canonical_upper_per_orientation=str(k),
                         retained_fraction=str(Fraction(k, r)),
                         upper_all_goals_and_orientations=str(24*k)))
    print(json.dumps(dict(
        scope='Upper bounds on shortest-word representations with exactly 8–11 runs and ≤23 turns. '
              'Counts include collisions between full colored endpoints.',
        legal_states=239500800*POP, rows=rows,
        caveat='No upper is below the full-state population. This gives no 24-turn witness '
               'or exclusion and does not count distinct states.'
    ), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
