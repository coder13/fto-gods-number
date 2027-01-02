"""Choose the least costly reachable label for each rank-nine short entrance.

All counts are deterministic. Use --anchors to extract the label map from
the normalizer table, or run against the checked-in copy of the map.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
import io
from pathlib import Path
import re
from struct import unpack

import corner_tail as ct
import label_verify
from terminal_mass import MASS, WEIGHT

LABELS = (*range(1, 11), 19)
ALL = (1 << len(LABELS)) - 1


def save_map(path, out):
    with path.open('rb') as f:
        assert unpack('<I', f.read(4)) == (0x414e4331,)
        f.seek(4*(3 + 24*16))
        rows = [unpack('<82I', f.read(4*82)) for _ in range(27)]
    with out.open('w') as f:
        for shape in sorted(ct.SHORT):
            print('shape', shape, *rows[shape], file=f)


def costs(root, hist):
    """Count residual completions at each label, after removing shape 1."""
    audit = (root/'choice-audit.log').read_text().splitlines()
    assert audit[1:4] == ['checked 52488 normalizers on 37260 representatives',
                          'checked 447120 physical patterns, 209952 short, 5520 lift fibres',
                          'exchange normalizes 288 distinct frames']
    assert audit[4:-1] == [f'label {j} patterns {w*81}' for j, w in enumerate(WEIGHT)]
    assert audit[-1] == 'matched 447120 labelled patterns across 288 frames'
    data = (root/'third.log').read_text()
    front = (root/'eight-front.log').read_text()
    mass, weight, seen = Counter(), Counter(), set()
    for row in (root/'choice-offsets.log').read_text().splitlines():
        key, s, w, *labels = row.split()
        s, w = int(s), int(w)
        assert key == 'shape' and s in ct.SHORT and s not in seen
        seen.add(s)
        assert f'shape {s} weight {w} positive ' in data
        labels = list(map(int, labels))
        assert len(labels) == 81 and set(labels) == set(LABELS)
        offsets, = re.findall(rf'^offsets {s} (.*)$', front, re.M)
        assert [e for e, j in enumerate(labels) if j == 8] == [
            int(pair.split('=')[0]) for pair in offsets.split()]
        values, = re.findall(rf'^edge {s} ([\d ]+)$', data, re.M)
        missed = list(map(int, values.split()))
        assert len(missed) == 81
        for j, n in zip(labels, missed):
            weight[j] += w*12
            mass[j] += w*n if s != 1 else 0
    assert seen == ct.SHORT
    assert weight == Counter({j: WEIGHT[j]*81 for j in LABELS})
    assert sum(mass.values()) == hist[1][0] == 10138955464
    assert mass[8] == 10718344
    mass[8] = 0
    return mass


def populations(root):
    """Invert the subset counts, then check every marginal and the two totals."""
    data = (root/'terminal.log').read_text()
    values = []
    for row in (root/'choice.log').read_text().splitlines():
        key, rank, subset, n = row.split()
        assert (key, rank, int(subset)) == ('choice', '9', len(values))
        values.append(int(n))
    assert len(values) == ALL + 1
    assert values[0] == ct.P[2] and values[ALL] == MASS[9]
    exact = values.copy()
    for i, j in enumerate(LABELS):
        bit = 1 << i
        for k in range(ALL + 1):
            if k & bit:
                exact[k] -= exact[k ^ bit]
        (forced, available), = re.findall(
            rf'^rank 9 label {j} weight {WEIGHT[j]} forced (\d+) available (\d+)$',
            data, re.M)
        assert values[ALL] - values[ALL ^ bit] == int(available)
        assert values[bit] - values[0] >= int(forced)
    assert min(exact) >= 0 and sum(exact[1:]) == ct.P[1]
    return values, exact


def choose(values, exact, mass):
    price = {j: Fraction(mass[j], WEIGHT[j]) for j in LABELS}
    assigned = {}
    remaining = ALL
    for j in sorted(LABELS, key=price.get):
        new = remaining ^ (1 << LABELS.index(j))
        assigned[j] = values[remaining] - values[new]
        remaining = new
    # Separate check from the exact support of each set of choices.
    check = Counter()
    for subset, n in enumerate(exact[1:], 1):
        check[min((j for i, j in enumerate(LABELS) if subset >> i & 1), key=price.get)] += n
    assert check == assigned and sum(assigned.values()) == ct.P[1]
    return sum(assigned[j]*price[j] for j in LABELS), assigned


def normalized(root, prior, budget=22):
    """Replace only measured histograms. Require dominance at every cut."""
    assert budget in (21, 22)
    short = budget == 21
    family = ct.SHORT if short else ct.LONG
    old = (root/('short-centres.log' if short else 'long-centres.log')).read_text()
    check = (root/'third.log').read_text()
    new = (root/('choice-21.log' if short else 'choice-normalize.log')).read_text()
    multi = {1, 10, 19} if short else {1, 14, 15, 16, 21, 22, 24, 25, 26}

    def hist(file, s):
        line, = re.findall(rf'^multiplicity {s} (.*)$', file, re.M)
        row = {int(n): int(k) for n, k in (pair.split('=') for pair in line.split())}
        assert len(row) == len(line.split()) and sum(row.values()) == ct.FIBRES
        assert all(0 <= n <= ct.C and k > 0 for n, k in row.items())
        return row

    assert len(new.splitlines()) == 3*len(multi)
    total = Counter()
    checked = 0
    for s in sorted(family | {1}):
        if s in multi:
            inp, = re.findall(rf'^input {s} active (\d+) kept (\d+) orbits (\d+) '
                              r'normalizations (\d+) misses (\d+)$', new, re.M)
            active, kept, orbits, ways, initial = map(int, inp)
            out, = re.findall(rf'^shape {s} weight (\d+) positive (\d+) open (\d+) '
                              r'probes (\d+) bases 33 elapsed [\d.]+$', new, re.M)
            w, positive, n, probes = map(int, out)
            assert active == positive and 0 < orbits <= kept <= active <= 369600
            assert ways*w == 24 and 2 <= ways <= 8 and probes == kept*8
            assert 0 <= n <= initial
            row = hist(new, s)
            assert n == sum(x*k for x,k in row.items())
            prefix = f'shape {s} weight {w} positive {positive} open {initial} '
            if not short and s == 1:
                assert prefix + f'{n} ' in check
                print('control shape 1', n, 'matched')
                continue
            assert prefix in old
            before = hist(old, s)
            assert initial == sum(x*k for x,k in before.items())
            # Every post-normalization failure was a direct failure.
            left = 0
            for x in reversed(range(ct.C+1)):
                left += before.get(x, 0) - row.get(x, 0)
                assert left >= 0
            assert left == 0
            checked += probes
            print('shape', s, 'direct', initial, 'all frames', n,
                  'peak', max(before), 'to', max(row))
        else:
            assert f'shape {s} weight 24 ' in old
            w, row = 24, hist(old, s)
        total.update({x: w*k for x, k in row.items()})
    assert sum(total.values())*12 == ct.FIBRES*ct.Q[3 if short else 2]
    result = ct.excess(total)
    assert all(a <= b for a,b in zip(result, prior))
    print('short' if short else 'long', 'scalar probes', checked, 'weighted misses', prior[0], 'to', result[0])
    return result


def lean(path, assigned, mass, best, entries, cost, peak):
    # The first class gets the explicit assignment only on the inclusive
    # side. The opposite (strict) side retains its smaller clipped bound.
    assert entries[0][0] == entries[1][0] == 1
    assert entries[1][4] < best < entries[0][4]
    assert (12*best).denominator == 1
    args, proof = [], []
    remaining = ct.P[1]
    for i, (j,n) in enumerate(assigned.items()):
        # The first label has zero cost, so no bound on x0 is needed.
        if i:
            args.append(f'    (p{i} : x{i}.length = {remaining})')
        else:
            assert mass[j] == 0
        args.extend([f'    (m{i} : a.total {j} {WEIGHT[j]} {mass[j]})',
                     f'    (r{i} : x{i+1} = a.unassigned {j} x{i})'])
        proof.append(f'  have c{i} := a.step m{i} r{i}')
        remaining -= n
    assert remaining == 0
    xs = ' '.join(f'x{k}' for k in range(len(assigned)+1))
    groups, clipped = [], []
    for k, (i,n,t,h,_) in enumerate(entries[1:], 1):
        groups.extend([f'    (b{k} : Bucket {ct.P[i]} {ct.Q[i]} {n})',
                       f'    (e{k} : b{k}.tail {t} {h})'])
        clipped.append(f'  have d{k} := b{k}.limit e{k}')
    path.write_text('\n'.join([
        'import Fto.LabelChoice', 'import Fto.BaseLimit', '', 'namespace Fto.LabelChoice',
        'open CornerTail', '',
        '-- Generated by upper/label_choice.py. The measured input counts,',
        '-- the transport of actual completions and the partition remain external.',
        'set_option maxHeartbeats 4000000', '',
        'theorem perLong31 {long : State → Prop}',
        f'    (terminal : ∀ y, long y → BaseLimit.AtMost y 22 {peak})',
        '    {b : State} (route : ∃ w : List Move, w.length ≤ 9 ∧ long (run b w)) :',
        f'    BaseLimit.AtMost b 31 {peak} := by',
        '  obtain ⟨w,hw,hit⟩ := route',
        '  exact BaseLimit.through (terminal _ hit) (by omega)', '',
        f'theorem firstChoices (a : Plan) ({xs} : List Nat)', *args,
        '    (last : x11 = []) :', f'    a.bill x0 ≤ {int(12*best)} := by',
        *proof, '  have stop : a.bill x11 = 0 := by simp [last, Plan.bill]',
        '  have empty : x11.length = 0 := by simp [last]', '  omega', '',
        f'theorem outside31Choice {{n : Nat}} (a : Plan) ({xs} : List Nat)', *args,
        '    (last : x11 = [])', *groups,
        '    (partition : 3456 * n ≤ 288 * a.bill x0 + b1.load + b2.load +',
        '      b3.load + b4.load + b5.load) :', f'    n ≤ {int(cost)} := by',
        f'  have first := firstChoices a {xs}',
        '    m0 r0', *[f'    p{i} m{i} r{i}' for i in range(1, len(assigned))],
        '    last', *clipped, '  omega', '',
        'end Fto.LabelChoice', '', '#print axioms Fto.LabelChoice.perLong31',
        '#print axioms Fto.LabelChoice.firstChoices',
        '#print axioms Fto.LabelChoice.outside31Choice', ''
    ]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('logs', type=Path, nargs='?', default=Path(__file__).parent/'results/repair')
    p.add_argument('--anchors', type=Path)
    p.add_argument('--lean', type=Path)
    p.add_argument('--with-21', action='store_true',
                   help='also refresh the short 21-turn histogram for the last two rows')
    args = p.parse_args()
    if not __debug__:
        p.error('enable assertions')
    root = args.logs
    if args.anchors:
        save_map(args.anchors, root/'choice-offsets.log')
    with redirect_stdout(io.StringIO()):
        label_verify.check(root)
        a = ct.lift_join(root, ct.matrix(root), eight=True)
        hist = ct.histograms(root, False)
    mass = costs(root, hist)
    values, exact = populations(root)
    best, assigned = choose(values, exact, mass)
    print('label projections misses assigned cost_floor')
    for j, n in assigned.items():
        print(j, WEIGHT[j], mass[j], n, n*mass[j]//WEIGHT[j])
    print('short first choices', sum(assigned.values()), 'cost', best)
    for j in LABELS:
        trial, _ = choose(values, exact, {**mass, j: 0})
        print('hypothetical closure', j, 'savings_floor', int(best-trial))
    old, entries = ct.allocate(a, hist, (1, 2, 3))
    assert int(old) == 5411031617905078434
    print('after choice only', int(old - entries[0][4] + best))
    hist[2] = normalized(root, hist[2])
    if args.with_21:
        hist[3] = normalized(root, hist[3], 21)
    _, entries = ct.allocate(a, hist, (1, 2, 3))
    for i, n, t, h, paid in entries:
        print('class', i, 'population', n, 'clip', t, 'excess', h, 'clipped', int(paid),
              'charged', int(min(best, paid) if i == 1 else paid))
    cost = sum(min(best, v) if i == 1 else v for i, _, _, _, v in entries)
    full, frac = divmod((ct.SIZE-int(cost))*10**10//ct.SIZE, 10**8)
    print('31 turns  outside at most', f'{int(cost):,}',
          'within at least', f'{full}.{frac:08d}%')
    if args.lean:
        lean(args.lean, assigned, mass, best, entries, cost, hist[2].index(0))


if __name__ == '__main__':
    main()
