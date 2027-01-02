"""Check the terminal_load summary and reproduce Fto.TerminalLoad's bounds.

The checker validates totals and arithmetic, not the underlying search.
Run with no arguments to read the checked-in logs, or pass their directory.
"""
from fractions import Fraction
from pathlib import Path
import re
import sys


MASS = (5520, 41280, 485568, 5218560, 57048840, 619174704, 6614267016,
        66027701124, 449491646892, 563400143844, 6617546556, 96)
WEIGHT = (12, 288, 288, 288, 288, 96, 288, 288, 96, 288, 288, 144, 288,
          288, 288, 288, 288, 288, 144, 96, 36, 144, 144, 144, 288, 72, 72)
LIMITS = {29: 3584840671066648474746, 30: 694034841033298123696,
          31: 38890046219688212131}
REFINED = {29: 3578176316740931726426, 30: 646314356340639260840,
           31: 20162378900547311980}


def census(folder):
    lines = (folder / 'terminal.log').read_text().splitlines()
    lines += (folder / 'r10.log').read_text().splitlines()

    def one(pattern):
        match, = [m for line in lines if (m := re.fullmatch(pattern, line))]
        return tuple(map(int, match.groups()))

    for r in range(1, 10):
        assert one(rf'rank {r} projections (\d+) elapsed .+')[0] == MASS[r]
    ratios, split = {}, {}
    for r in (7, 8, 9, 10):
        prefix = f'rank {r} '
        row, = [line.split() for line in lines if line.startswith(prefix + 'distinct ')]
        sizes = list(map(int, row[5:]))
        assert row[4] == 'sizes' and 0 < int(row[3]) <= MASS[r]
        assert len(sizes) == 27 and sizes[0] == 0 and sum(sizes) == MASS[r]
        labels = [one(prefix + rf'label {j} weight (\d+) forced (\d+) available (\d+)')
                  for j in range(1, 27)]
        assert tuple(w for w, _, _ in labels) == WEIGHT[1:]
        assert all(0 <= f <= a <= MASS[r] for _, f, a in labels)
        assert sum(f for _, f, _ in labels) == sizes[1]
        assert sum(a for _, _, a in labels) == sum(i * n for i, n in enumerate(sizes))
        mask, p, q, short, long, both = one(
            prefix + r'max_mask (\d+) projections (\d+) weight (\d+) '
            r'only_short (\d+) only_long (\d+) either (\d+)')
        assert short + long + both == MASS[r]
        assert mask == (1 << 26 if r == 7 else (1 << 27) - 2)
        assert q == sum(w for j, w in enumerate(WEIGHT) if mask >> j & 1)
        assert p == (labels[25][1] if r == 7 else MASS[r])
        ratios[r] = Fraction(p, q)
        assert all(f*q <= w*p for w, f, _ in labels)
        s, l, gap, witness = one(prefix + r'short_first (\d+) long_only (\d+) '
                                r'excess (\d+) witness (\d+)')
        ok, low, high = one(prefix + r'feasible (\d+) lower (\d+) upper (\d+)')
        assert (s, l) == (short + both, long)
        assert (gap == 0) == (witness == 0) == (r >= 9)
        assert ok == int(r >= 8)
        if ok:
            assert low == {8: 202155423028, 9: 56215569576, 10: 4836}[r]
            assert long <= low <= high <= MASS[r] - short
            alpha, beta = Fraction(MASS[r] - low, 2592), Fraction(low, 2916)
            assert alpha >= beta and alpha * 2592 + beta * 2916 == MASS[r]
            assert all(f <= w * (alpha if (526334 >> j) & 1 else beta)
                       for j, (w, f, _) in enumerate(labels, 1))
            split[r] = beta, alpha - beta
        print(f'rank {r}  single label {sizes[1]:,}  max ratio {p}/{q}'
              + (f'  long allocation {low:,}' if ok else ''))
    return ratios, split


def short_tails(folder):
    shapes = {1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 19}
    score = (folder / 'score21.log').read_text()
    rows = [tuple(map(int, x)) for x in re.findall(
        r'^shape (\d+) complete (\d+) missing (\d+) weight (\d+)$', score, re.M)]
    assert [j for j, *_ in rows] == list(range(27))
    assert sum(k for _, k, _, _ in rows) == 672941
    assert sum(n * w for _, _, n, w in rows) == 10771300694373
    s21 = sum(n * w for j, _, n, w in rows if j in shapes)
    assert s21 == 2660541035864
    log = (folder / 'short.log').read_text()
    survey = [tuple(map(int, x)) for x in re.findall(
        r'^shape (\d+) weight (\d+) positive (\d+) open (\d+) (\d+) (\d+) (\d+) '
        r'audited (\d+) elapsed .+$', log, re.M)]
    assert [j for j, *_ in survey] == sorted(shapes)
    total = [0] * 4
    for j, w, keys, n, d0, d1, d2, checks in survey:
        assert rows[j][3] == w and 0 < keys <= 369600 and checks > 0
        assert 0 <= d2 <= d1 <= d0 <= n <= 933120 * keys
        for i, count in enumerate((n, d0, d1, d2)):
            total[i] += w * count
    reported, = [x for x in log.splitlines() if x.startswith('weighted ')]
    assert total == list(map(int, reported.split()[1:])) and total[0] == 184078938424
    # The separately completed shape 1 pilot closes its entire post-d2 list.
    assert survey[0][0:2] == (1, 8) and survey[0][6] == 21874291
    s22 = total[-1] - 8 * 21874291
    assert s22 == 42196542016
    print(f'short tail 21 {s21:,}  22 {s22:,}  sampled CPU checks {sum(s[-1] for s in survey):,}')
    return {21: s21, 22: s22}


def main(folder):
    ratios, split = census(folder)
    short = short_tails(folder)
    # Chaudhary §§5–6. Replace the two deepest rows by the lengths
    # of their explicit solutions. These are upper limits on hard tails.
    tails = {}
    tails[22] = 307366026849 + 56604290
    tails[21] = tails[22] + 5888866994371 + 25644745 + 3
    tails[20] = tails[21] + 23052443371951 + 7233174
    tails[19] = tails[20] + 40267258644491 + 1612670
    lifts = 81 * 369600 * 960
    total = sum(MASS) * lifts
    assert total == 31408133379194880000000
    print(f'fixed-corner positions {total:,}')
    for n, expected in LIMITS.items():
        bound = refined = MASS[11] * lifts
        for r in range(n - 22, 11):
            k = n - r
            bound += ratios[r] * tails[k]
            if k in short and r in split:
                beta, premium = split[r]
                refined += beta * tails[k] + premium * short[k]
            else:
                refined += ratios[r] * tails[k]
        limit = bound.numerator // bound.denominator
        assert limit == expected
        tighter = refined.numerator // refined.denominator
        assert tighter == REFINED[n] and tighter < limit
        # Truncate the guaranteed fraction downwards to eight decimal places.
        for label, count in [('base', limit), ('split', tighter)]:
            a, b = divmod((total - count) * 10**10 // total, 10**8)
            print(f'{n} turns  {label}  outside at most {count:,}  within at least {a}.{b:08d}%')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit('usage: python3 upper/terminal_mass.py [log directory]')
    main(Path(sys.argv[1]) if len(sys.argv) == 2 else
         Path(__file__).resolve().parent / 'results/repair')
