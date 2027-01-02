"""Bound the number of starts needing 32 turns by opposite-side priority.

The ordinary and short distances and the two ORW1 score files are external.
This checks the saved summaries, optimizes integer corner thresholds and
writes the numerical specialization of Fto.CornerTail.Bucket.limit.
"""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import re

import terminal_mass


C = 11520
FIBRES = 81 * 369600
SIZE = 31408133379194880000000
SHORT = set(range(1, 9)) | {10, 11, 19}
LONG = set(range(1, 27)) - SHORT
P = [522815589504, 507184574268, 56215569576, 6617541720, 4932]
Q = [None, 2592, 2916, 2592]


def matrix(root):
    text = (root / 'priority.log').read_text()
    rows = re.findall(r'^priority (\d+) projections (\d+) ordered \[([\d, ]+)\]$', text, re.M)
    assert [int(r) for r, _, _ in rows] == list(range(5))
    assert [int(p) for _, p, _ in rows] == P
    a = [list(map(int, row.split(', '))) for _, _, row in rows]
    assert all(len(row) == 5 for row in a)
    assert P[1] + P[2] == terminal_mass.MASS[9]
    assert P[3] + P[4] == sum(terminal_mass.MASS[10:])
    for i, row in enumerate(a):
        assert sum(row) == P[i] * FIBRES * 960
        assert all(x == a[j][i] and x % 960 == 0 for j, x in enumerate(row))
    assert sum(map(sum, a)) == SIZE
    assert a[2][2] == 83743683216867797760
    for i, expected in enumerate((8546949121628460337920, 104574512581595550720,
                                  1155720372584474880, 28800000), 1):
        assert sum(sum(row[i:]) for row in a[i:]) == expected
    return a


def lift_join(root, a, eight=False):
    """Split S by nine-turn entrances to shape 1 or an optional second family."""
    text = (root / ('eight-join.log' if eight else 'liftjoin.log')).read_text()
    audit = (root / ('eight-audit.log' if eight else 'liftjoin-audit.log')).read_text()
    family = 'shape 1 or label 8' if eight else 'shape 1'
    for log in (audit, text):
        assert log.splitlines().count('matched 7776 patterns across 288 frames') == 1 + int(eight)
        if eight:
            assert 'seed 8 lifts ' + ' '.join(map(str, range(81))) in log.splitlines()
        assert len(re.findall(r'^seed \d+ lifts \d+ \d+ \d+$', log, re.M)) == 11
    preimages = 2434624 if eight else 2412288
    assert (f'verified 1809216 labelled moves, {preimages} line preimages and '
            '117934080 ordered triples') in audit.splitlines()
    assert 'exchange normalizes 288 distinct frames' in audit.splitlines()
    assert re.search(r'^edge orbits 10568 full \d+ permutations 239500800$', text, re.M)
    # Verify the lift histograms against the rank marginals and the first
    # calculation which did not build or use the joint edge action.
    ranks = (root / 'priority.log').read_text()
    previous = (root / 'lifts.log').read_text()
    for r in range(1, 10):
        row, = (s for s in text.splitlines() if s.startswith(f'lifts {r} '))
        counts = {int(n): int(k) for n, k in (p.split('=') for p in row.split()[2:])}
        if eight:
            old, = (s for s in previous.splitlines() if s.startswith(f'lifts {r} '))
            prior = {int(n): int(k) for n, k in (p.split('=') for p in old.split()[2:])}
            assert max(prior) < 81 and set(counts) <= set(prior) | {81}
            assert all(counts.get(n, 0) <= k for n, k in prior.items())
            if r >= 7:
                available, = re.findall(rf'^rank {r} label 8 weight 96 forced \d+ available (\d+)$',
                                        (root/'terminal.log').read_text(), re.M)
                assert counts[81] == int(available)
                gain = sum((81-n)*(k-counts.get(n,0)) for n,k in prior.items())
                print(f'rank {r}  label 8 fully covered {counts[81]:,}  additional lifts {gain:,}'
                      f'  additional one side {gain*369600*960:,}')
        else:
            assert row in previous.splitlines()
        assert len(counts) == len(row.split()) - 2
        assert min(counts) == 3 and max(counts) <= 81 and min(counts.values()) > 0
        ordinary, = re.findall(rf'^ordinary {r} short \[([0-9, ]+)\]$', ranks, re.M)
        total = sum(counts.values())
        assert total == int(ordinary.split(', ')[r])
        marked = sum(n * k for n, k in counts.items())
        assert f'rank {r} projections {total} covered {marked} of {81*total} ' in text
        if r >= 7:
            print(f'rank {r}  covered lifts {marked:,} of {81*total:,}  range {min(counts)}..{max(counts)}'
                  f'  one side {marked*369600*960:,} positions in {r+22} moves')
    rows = re.findall(r'^joint (\d) ([0-9 ]+)$', text, re.M)
    assert [int(i) for i, _ in rows] == list(range(6))
    b = [list(map(int, row.split())) for _, row in rows]
    assert all(len(row) == 6 for row in b)
    for i, row in enumerate(b):
        assert all(x == b[j][i] and x % 960 == 0 for j, x in enumerate(row))
        for j in range(5):
            if i < 5:
                merged = sum(b[k][l] for k in ([1, 5] if i == 1 else [i])
                             for l in ([1, 5] if j == 1 else [j]))
                assert merged == a[i][j]
    assert sum(b[5]) == marked*369600*960
    through_one = 2 * sum(b[5]) - b[5][5]
    relevant = through_one - 2 * b[5][0]
    before = sum(sum(row[1:]) for row in a[1:])
    after = sum(sum(row[1:5]) for row in b[1:5])
    assert before - after == relevant
    print(f'{family}  either side {through_one:,}  among both ranks >=9 {relevant:,} of {before:,}')
    print(f'after {family} {after:,} of the previous two-sided remainder')
    return [row[:5] for row in b[:5]]


def histograms(root, partial):
    _, split = terminal_mass.census(root)
    short = terminal_mass.short_tails(root)
    for i, rank in ((1, 9), (3, 10)):
        beta, extra = split[rank]
        assert beta + extra == Fraction(P[i], Q[i])
        if rank == 9:
            assert beta == Fraction(P[2], Q[2])
    prior = {int(row[1]): tuple(map(int, row[3:4] + row[5:6] + row[7:11]))
             for line in (root / 'short.log').read_text().splitlines()
             if (row := line.split()) and row[0] == 'shape'}
    scores = {int(row[1]): (int(row[7]), int(row[5]), 369600 - int(row[3]))
              for line in (root / 'score21.log').read_text().splitlines()
              if (row := line.split()) and row[0] == 'shape'}
    result = {}
    for i, name, group in ((1, 'third', SHORT), (2, 'long-centres', LONG),
                           (3, 'short-centres', SHORT)):
        path = root / (name + '.log')
        text = '' if partial and not path.exists() else path.read_text()
        freq = {}
        rows = {}
        edges = {}
        for line in text.splitlines():
            row = line.split()
            if not row or row[0] not in ('multiplicity', 'edge', 'shape'):
                continue
            j = int(row[1])
            assert j in group
            if row[0] == 'multiplicity':
                assert j not in freq
                freq[j] = {int(x): int(y) for x, y in (p.split('=') for p in row[2:])}
                assert len(freq[j]) == len(row) - 2
                assert sum(freq[j].values()) == FIBRES
                assert all(0 <= n <= C and k > 0 for n, k in freq[j].items())
            elif row[0] == 'edge':
                assert i == 1 and j not in edges
                edges[j] = list(map(int, row[2:]))
                assert len(edges[j]) == 81 and min(edges[j]) >= 0
            else:
                assert j not in rows and row[2:7:2] == ['weight', 'positive', 'open']
                assert row[-4] == 'audited' and row[-2] == 'elapsed'
                w, positive, n, audit = map(int, (row[3], row[5], row[-5], row[-3]))
                assert w == scores[j][0] and 0 < positive <= 369600
                assert n == sum(x * count for x, count in freq[j].items())
                if i == 1:
                    assert (w, positive, *map(int, row[7:11])) == prior[j]
                    assert len(row) == 16 and n <= prior[j][-1] and n == sum(edges[j])
                    assert audit > 0
                else:
                    assert len(row) == 12 and audit == 32
                    if i == 3:
                        assert (w, n, positive) == scores[j]
                rows[j] = w, n, audit
        if not partial:
            assert rows.keys() == group == freq.keys()
            if i == 1:
                assert group == edges.keys()
                total = [sum(prior[j][0] * prior[j][k] for j in group) for k in range(2, 6)]
                total.append(sum(w * n for w, n, _ in rows.values()))
                assert 'weighted ' + ' '.join(map(str, total)) in text.splitlines()
                assert rows[1][1] == 6001313
            else:
                budget = 22 if i == 2 else 21
                weight = sum(w for w, _, _ in rows.values())
                total = sum(w * n for w, n, _ in rows.values())
                assert f'budget {budget} weight {weight} weighted {total}' in text.splitlines()
                assert i == 2 or total == short[21]
        together = Counter()
        for j in sorted(group):
            w, old, _ = scores[j]
            if i == 1 and j == 1:
                # This shape has its own completed 22-turn proof data.
                together[0] += w * FIBRES
            elif j in rows:
                together.update({n: w * count for n, count in freq[j].items()})
            else:
                # For live diagnostics only. Maximize the excess at every
                # threshold by concentrating all old misses into full rows.
                assert partial
                limit = prior[j][-1] if i == 1 else old
                full, left = divmod(limit, C)
                together[C] += w * full
                together[left] += w
                together[0] += w * (FIBRES - full - 1)
        assert sum(together.values()) * 12 == FIBRES * Q[i]
        assert min(together.values()) >= 0
        result[i] = excess(together)
        print(f'class {i}  shapes {len(rows)}/{len(group)}  checks {sum(r[2] for r in rows.values()):,}'
              f'  misses {result[i][0]:,}  peak {result[i].index(0)}')
    return result


def excess(together):
    tail = [0] * (C + 1)
    above = 0
    for t in reversed(range(C)):
        above += together[t+1]
        tail[t] = tail[t+1] + above
    assert tail[0] == sum(n * count for n, count in together.items())
    return tail


def charge(i, n, tail):
    p, q = P[i], Q[i]
    # Compare integer numerators, including the two endpoints.
    num, t = min((q * t * n + C * p * h, t) for t, h in enumerate(tail))
    return i, n, t, tail[t], Fraction(num, q * C)


def allocate(a, hist, order):
    entries = []
    for k, i in enumerate(order):
        later = (*order[k+1:], 4)
        extra = sum(a[i][j] for j in later)
        for n in (a[i][i] + extra, extra):
            entries.append(charge(i, n, hist[i]))
    assert sum(v[1] for v in entries) + a[4][4] == sum(sum(r[1:]) for r in a[1:])
    return sum(v[4] for v in entries), entries


def lean(out, order, entries, limit, name='outside31'):
    args, inputs, proof = [], [], []
    for k, (i, n, t, h, _) in enumerate(entries):
        args.append(f'    (b{k} : Bucket {P[i]} {Q[i]} {n})')
        inputs.append(f'    (e{k} : b{k}.tail {t} {h})')
        proof.append(f'  have a{k} := b{k}.limit e{k}')
    out.write_text('\n'.join([
        'import Fto.CornerTail', '', 'namespace Fto.CornerTail', '',
        '-- Generated by upper/corner_tail.py. For each priority class,',
        '-- charge its row from the diagonal on, then its strict upper row.',
        '-- This order is ' + ', '.join(map(str, order)) + '. Class 4 on both sides has a separate 29-turn check.',
        'theorem ' + name + ' {n : Nat}', *args, *inputs,
        '    (partition : 3456 * n ≤ b0.load + b1.load + b2.load + b3.load + b4.load + b5.load) :',
        f'    n ≤ {limit} := by', *proof, '  omega', '',
        'end Fto.CornerTail', '', '#print axioms Fto.CornerTail.' + name, ''
    ]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('logs', type=Path, nargs='?', default=Path(__file__).resolve().parent / 'results/repair')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--lean', type=Path)
    mode.add_argument('--partial', action='store_true', help='live diagnostic using conservative missing rows')
    p.add_argument('--label-eight', action='store_true', help='include the independently checked 22-turn label')
    args = p.parse_args()
    if not __debug__:
        raise SystemExit('enable Python assertions')
    a = matrix(args.logs)
    if not args.partial or (args.logs / 'liftjoin.log').is_file():
        reduced = lift_join(args.logs, a)
    else:
        reduced = a
    if args.label_eight:
        if args.partial:
            p.error('label eight requires complete inputs')
        import label_verify
        label_verify.check(args.logs)
        old = reduced
        reduced = lift_join(args.logs, a, eight=True)
        assert all(0 <= reduced[i][j] <= old[i][j] for i in range(5) for j in range(5))
        gain = sum(sum(row[1:]) for row in old[1:]) - sum(sum(row[1:]) for row in reduced[1:])
        print(f'additional coverage among both ranks >=9 {gain:,}')
    hist = histograms(args.logs, args.partial)
    options = []
    for order in permutations((1, 2, 3)):
        bound, entries = allocate(reduced, hist, order)
        print(f'order {order} outside {int(bound):,}')
        options.append((bound, order, entries))
    bound, order, entries = min(options)
    print(f'best without shape 1 entrance filter {int(min(allocate(a, hist, o)[0] for o in permutations((1, 2, 3)))):,}')
    for i, n, t, h, v in entries:
        print(f'class {i}  population {n:,}  clip {t}  excess {h:,}  contribution {int(v):,}')
    limit = int(bound)
    a, b = divmod((SIZE - limit) * 10**10 // SIZE, 10**8)
    if args.partial:
        print('Diagnostic only. Incomplete shapes use old counts.')
    print(f'31 turns  outside at most {limit:,}  within at least {a}.{b:08d}%')
    if args.lean:
        lean(args.lean, order, entries, limit, 'outside31Eight' if args.label_eight else 'outside31')


if __name__ == '__main__':
    main()
