"""Check a 31-turn exception ceiling using the 81 lift widths of each start.

Only the arithmetic is reproduced here. Large search and transport inputs
remain external, as in the earlier corner-tail calculation. Python 3.10+.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
import gzip
import io
from itertools import accumulate
from pathlib import Path
import re

import corner_tail as ct
import label_choice as lc
import label_verify as lv
import seven31
from terminal_mass import WEIGHT

HERE = Path(__file__).resolve().parent
ROOT = HERE / 'results' / 'repair'
LABELS = tuple(j for j in range(1, 27) if j not in lc.LABELS)
SHAPES = sorted(ct.LONG)
P = ct.P[2]
SCALE = 12 * 288
PRIOR = 4642790313224574830
BITS = {j: 1 << i for i, j in enumerate(LABELS)}
ALL = (1 << len(LABELS)) - 1


def read(run, name):
    path = run / f'long31-{name}.log'
    with gzip.open(str(path) + '.gz', 'rt') if not path.exists() else path.open() as f:
        return f.read().splitlines()


def subsets(run):
    lines = read(run, 'rank')
    old = (ROOT/'terminal.log').read_text().splitlines()
    census = lambda rows: [s.split(' elapsed ')[0] for s in rows
                           if s.startswith(('weighted ', 'rank '))]
    assert census(lines) == census(old)
    assert [s for s in lines if s.startswith('choice ')] == (
        ROOT/'choice.log').read_text().splitlines()
    exact = {}
    for s in lines:
        if not s.startswith('long-set '):
            continue
        _, raw, count = s.split()
        raw, count = int(raw), int(count)
        assert raw and raw & ~sum(1 << j for j in LABELS) == 0 and count > 0
        mask = sum(BITS[j] for j in LABELS if (raw >> j) & 1)
        assert mask not in exact
        exact[mask] = count
    assert sum(exact.values()) == P and len(exact) == 30201
    zeta = [exact.get(i, 0) for i in range(ALL + 1)]
    for j, bit in BITS.items():
        f, = re.findall(rf'^rank 9 label {j} weight {WEIGHT[j]} forced (\d+) available ',
                        '\n'.join(old), re.M)
        assert exact[bit] == int(f)
        for mask in range(ALL + 1):
            if mask & bit:
                zeta[mask] += zeta[mask ^ bit]
    assert zeta[0] == 0 and zeta[ALL] == P
    # Recheck the former proportional capacity bound. Every subset
    # contains at most P * (its weight)/2916 forced projections.
    for mask, n in enumerate(zeta):
        q = sum(WEIGHT[j] for j in LABELS if mask & BITS[j])
        assert n * ct.Q[2] <= P * q
    print('long starts', P, 'distinct sets', len(exact),
          'forced', sum(exact[b] for b in BITS.values()))
    return exact, zeta


def widths(run, entries):
    frame, edge, *rows = read(run, 'widths')
    assert frame == 'exchange normalizes 288 distinct frames'
    assert edge == 'edge orbits 10568 full 833040 permutations 239500800'
    assert len(rows) == len(entries) == 2
    out = []
    for side, (row, (i, n, *_)) in enumerate(zip(rows, entries)):
        parts = row.split()
        assert i == 2 and parts[:4] == ['widths', str(side), 'starts', str(P)]
        assert parts[-2:] == ['positions', str(n)]
        sizes = list(map(int, parts[4:-2]))
        assert len(sizes) == 81 and sum(sizes)*960 == n
        assert 0 <= sizes[-1] <= sizes[0] <= 369600*P
        assert sizes == sorted(sizes, reverse=True)
        out.append(sizes)
    return out


def profiles(run, previous):
    audit = read(run, 'lift')
    reference = (ROOT/'choice-audit.log').read_text().splitlines()
    assert audit[:2] + audit[-1:] == reference[:3]
    row, = [s for s in audit if s.startswith('every nonzero long fibre,')]
    slots = list(map(int, row.split('[')[1].removesuffix(']').split(', ')))
    assert len(slots) == 27 and sum(slots) == 81
    assert {s for s, k in enumerate(slots) if k} == set(SHAPES)
    old = (ROOT/'long-centres.log').read_text().splitlines()
    normalized = (ROOT/'choice-normalize.log').read_text().splitlines()
    lines = read(run, 'bases')
    assert len(lines) == (len(LABELS) + 4)*len(SHAPES)
    hist = {}
    probes = 0
    for s in SHAPES:
        data = [line for line in lines if line.split(' ', 2)[1] == str(s)]
        inp, labels, *corners, combined, total = data
        assert labels.startswith(f'labels {s} ')
        values = list(map(int, labels.split()[2:]))
        assert len(values) == 81 and Counter(values) == {j: WEIGHT[j]//36 for j in LABELS}
        active, kept, orbits, ways, initial = map(int, re.fullmatch(
            rf'input {s} active (\d+) kept (\d+) orbits (\d+) normalizations (\d+) misses (\d+)',
            inp).groups())
        w, keys, left, tests = map(int, re.fullmatch(
            rf'shape {s} weight (\d+) positive (\d+) open (\d+) probes (\d+) bases 33 elapsed [\d.]+',
            total).groups())
        assert 0 < orbits <= kept <= active == keys <= 369600 and tests == kept*8
        assert ways*w == 24 and slots[s]*3 == w and 0 <= left <= initial
        assert combined.startswith(f'multiplicity {s} ')
        assert combined in (normalized if ways > 1 else old)
        assert any(row.startswith(f'shape {s} weight {w} positive {active} open {initial} ')
                   for row in old)
        counts = Counter()
        assert len(corners) == len(LABELS)
        for j, line in zip(LABELS, corners):
            assert line.startswith(f'corners {s} {j} ')
            entries = line.split()[3:]
            freq = Counter({int(x): int(n) for x, n in (a.split('=') for a in entries)})
            assert len(freq) == len(entries) and min(freq.values()) > 0
            assert min(freq) >= 0 and max(freq) <= ct.C
            assert sum(freq.values()) == values.count(j)*369600
            counts.update(freq)
            hist[s,j] = freq
        assert combined.split()[2:] == [f'{x}={counts[x]}' for x in sorted(counts)]
        assert sum(k*n for k, n in counts.items()) == left
        probes += tests
    peak = previous.index(0)
    assert peak == max(max(v) for v in hist.values())
    # H(t) and its finite difference are independently checked below.
    tails = {key: ct.excess(freq)[:peak+1] for key, freq in hist.items()}
    for t in range(peak+1):
        assert sum(3*slots[s]*h[t] for (s, j), h in tails.items()) == previous[t]
    print('label histograms', len(hist), 'prior cuts matched', peak+1, 'scalar probes', probes)
    return slots, tails, hist, peak


def factor(j):
    assert 288 % WEIGHT[j] == 0
    return SCALE // WEIGHT[j]


def assign(mass, zeta):
    left = ALL
    order = sorted(LABELS, key=lambda j: factor(j)*mass[j])
    counts = {}
    for j in order:
        rest = left ^ BITS[j]
        counts[j] = zeta[left] - zeta[rest]
        left = rest
    assert sum(counts.values()) == P and min(counts.values()) >= 0
    return counts


def cuts_for(counts, sizes, slots, tails, peak):
    """For fixed assignments price each additional unit of cutoff.

    Trying all prefixes of decreasing saving per lift suffices to find
    a good schedule. The proof uses only the chosen cutoffs. It does
    not require optimality of the schedule or convergence of iteration.
    """
    top = list(accumulate(sizes, initial=0))
    cuts = dict.fromkeys(SHAPES, 0)
    selected = set(SHAPES)
    for t in range(1, peak+1):
        # 3 * slots[s] cancels the division by the number of lifts.
        rates = {s: sum(3*factor(j)*counts[j]*(tails[s,j][t-1]-tails[s,j][t])
                        for j in LABELS) for s in SHAPES}
        order = sorted(SHAPES, key=rates.get, reverse=True)
        best = k = width = gain = 0
        for i, s in enumerate(order, 1):
            width += slots[s]
            gain += rates[s]*slots[s]
            value = gain - 288*top[width]
            if value > best:
                best, k = value, i
        if not k:
            break
        assert selected.issuperset(order[:k])
        selected = set(order[:k])
        for s in selected:
            cuts[s] += 1
    return cuts


def price(cuts, sizes, slots, tails, zeta):
    mass = {j: sum(3*slots[s]*tails[s,j][cuts[s]] for s in SHAPES) for j in LABELS}
    counts = assign(mass, zeta)
    ordered = sorted((cuts[s] for s in SHAPES for _ in range(slots[s])), reverse=True)
    base = sum(x*y for x, y in zip(ordered, sizes, strict=True))
    bill = sum(factor(j)*mass[j]*n for j,n in counts.items())
    return 288*base + bill, counts, mass, ordered, base


def optimize(side, prior, sizes, data, sets):
    slots, tails, hist, peak = data
    exact, zeta = sets
    # The old method used the same cutoff on every lift. Measure
    # label choice alone first, then allow the cutoffs to vary.
    initial = [price(dict.fromkeys(SHAPES, t), sizes, slots, tails, zeta)
               for t in range(peak+1)]
    start = min(range(len(initial)), key=lambda t: initial[t][0])
    best = initial[start][0]
    print('side', side, 'prior', int(prior[4]), 'label only', best//SCALE, 'uniform cut', start)
    assert Fraction(best, SCALE) <= prior[4]
    chosen = dict.fromkeys(SHAPES, start)
    for t in (start, 0, prior[2]):
        cost, counts = initial[t][:2]
        while True:
            cuts = cuts_for(counts, sizes, slots, tails, peak)
            new, counts = price(cuts, sizes, slots, tails, zeta)[:2]
            if new < best:
                best, chosen = new, cuts
            if new >= cost:
                break
            cost = new
    total, counts, mass, ordered, base = price(chosen, sizes, slots, tails, zeta)
    assert total == best
    # Recompute the full price directly without zeta counts, finite
    # differences, or sorted-width scalar products.
    assigned = Counter()
    for mask, n in exact.items():
        j = next(j for j in counts if BITS[j] & mask)
        assert all(mass[j]*factor(j) <= mass[k]*factor(k) for k in LABELS if BITS[k] & mask)
        assigned[j] += n
    assert assigned == counts
    assert base == sum(sum(sizes[:sum(slots[s] for s in SHAPES if chosen[s] >= h)])
                       for h in range(1, max(ordered)+1))
    check = Fraction(base,12)
    for j in counts:
        n = sum(3*slots[s]*max(x-chosen[s], 0)*k
                for s in SHAPES for x,k in hist[s,j].items())
        assert n == mass[j]
        check += Fraction(assigned[j]*n, WEIGHT[j])
    assert check*SCALE == total
    print('cuts', *(f'{s}={chosen[s]}' for s in SHAPES))
    print('base', base, 'scaled tail', total-288*base, 'charged', total//SCALE)
    for j in counts:
        print('label', j, 'weight', WEIGHT[j], 'tail', mass[j], 'starts', counts[j])
    return total, counts, mass, ordered, base


def entries(counts, mass):
    return '[\n' + ',\n'.join(f'  ⟨{j}, {WEIGHT[j]}, {mass[j]}, {n}⟩' for j,n in counts.items()) + ']'


def vec(data):
    return '[\n' + ',\n'.join('  ' + ', '.join(map(str, data[i:i+6]))
                                 for i in range(0, len(data), 6)) + ']'


def numerical(path, short, rest, sizes, rows, bound):
    text = ['import Fto.LiftWidth', '', 'namespace Fto.LiftWidth.Long31', 'open CornerTail', '',
            '-- Generated by upper/long31.py. Underlying rank, lift, transport,',
            '-- witness and partition data remain external assumptions.',
            'set_option maxRecDepth 4096', 'set_option maxHeartbeats 4000000', '',
            'def short : List Entry := ' + entries(*short), '']
    for i, (width, (total, counts, mass, ordered, _)) in enumerate(zip(sizes, rows)):
        text.extend([f'def sizes{i} : List Nat := ' + vec(width), '',
                     f'def cuts{i} : List Nat := ' + vec(ordered), '',
                     f'def route{i} : List Entry := ' + entries(counts, mass), '',
                     f'theorem charge{i} (a : Table) (xs : List Nat)',
                     f'    (s : Schedule a.plan xs route{i}) (w : a.totals xs = sizes{i})',
                     f'    (c : a.cuts = cuts{i}) : 288 * a.load xs ≤ {total} := by',
                     '  have h := a.scheduled s', '  rw [w, c] at h',
                     '  exact Nat.le_trans h (by decide)', ''])
    short_cost = sum(factor(j)*n*short[1][j] for j,n in short[0].items())
    text.extend(['theorem outside31 {n : Nat} (a : LabelChoice.Plan) (xs : List Nat)',
                 '    (f : Schedule a xs short)'])
    for i, (k, n, t, h, _) in enumerate(rest):
        text.extend([f'    (b{i} : Bucket {ct.P[k]} {ct.Q[k]} {n})',
                     f'    (e{i} : b{i}.tail {t} {h})'])
    for i in range(2):
        text.extend([f'    (a{i} : Table) (xs{i} : List Nat)',
                     f'    (s{i} : Schedule a{i}.plan xs{i} route{i})',
                     f'    (w{i} : a{i}.totals xs{i} = sizes{i}) (c{i} : a{i}.cuts = cuts{i})'])
    text.extend(['    (partition : 3456 * n ≤ 288 * a.bill xs + b0.load +',
                 '      288 * a0.load xs0 + 288 * a1.load xs1 + b1.load + b2.load) :',
                 f'    n ≤ {bound} := by',
                 f'  have first : 288 * a.bill xs ≤ {short_cost} := Nat.le_trans f.limit (by decide)',
                 '  have i0 := charge0 a0 xs0 s0 w0 c0',
                 '  have i1 := charge1 a1 xs1 s1 w1 c1',
                 '  have j0 := b0.limit e0', '  have j1 := b1.limit e1', '  have j2 := b2.limit e2',
                 '  omega', '', 'end Fto.LiftWidth.Long31', '',
                 '#print axioms Fto.LiftWidth.Long31.outside31', ''])
    path.write_text('\n'.join(text))


def previous():
    with redirect_stdout(io.StringIO()):
        lv.check(ROOT)
        a = ct.lift_join(ROOT, ct.matrix(ROOT), eight=True)
        hist = ct.histograms(ROOT, False)
        mass = lc.costs(ROOT, hist)
        mass[7] = seven31.update(ROOT, HERE/'results/mixed31')
        short, counts = lc.choose(*lc.populations(ROOT), mass)
        hist[2] = lc.normalized(ROOT, hist[2])
        hist[3] = lc.normalized(ROOT, hist[3], 21)
        _, prices = ct.allocate(a, hist, (1, 2, 3))
    assert [p[0] for p in prices] == [1, 1, 2, 2, 3, 3]
    assert prices[0][-1] > short > prices[1][-1]
    assert int(short + sum(p[-1] for p in prices[1:])) == PRIOR
    rest = [prices[i] for i in (1, 4, 5)]
    return (counts, mass), short + sum(p[-1] for p in rest), rest, prices[2:4], hist[2]


def main():
    if not __debug__:
        raise SystemExit('enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, default=HERE/'results/long31')
    parser.add_argument('--lean', type=Path)
    args = parser.parse_args()
    short, fixed, rest, old, hist = previous()
    sets = subsets(args.run)
    sizes = widths(args.run, old)
    data = profiles(args.run, hist)
    # Retain the old 225-cell profile as a cross-check. Apply the
    # exhaustive detour refinement only to the completed cell.
    from long31_cell import refine
    data = refine(data)
    rows = [optimize(i, old[i], sizes[i], data, sets) for i in range(2)]
    # The verified two-step maximum is sufficient at both selected
    # cutoffs. A changed schedule below it requires a new comparison.
    for _,_,_,cuts,_ in rows:
        assert min(cuts) >= 95
    bound = int(fixed + sum(Fraction(row[0], SCALE) for row in rows))
    assert bound < PRIOR
    full, frac = divmod((ct.SIZE-bound)*10**10//ct.SIZE, 10**8)
    print('outside at most', f'{bound:,}', 'within at least', f'{full}.{frac:08d}%')
    print('reduction in upper count', PRIOR-bound)
    if args.lean:
        numerical(args.lean, short, rest, sizes, rows, bound)


if __name__ == '__main__':
    main()
