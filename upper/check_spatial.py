"""Check compact spatial transfers against the folded runs, then extend the union.

Run from data/upper. Assumes the earlier check_layers audit and the marginal
census. Each new minimum is disjoint from every earlier minimum and the
mixed branch. Only intersection with the combined cutoff needs counting.
"""
from argparse import ArgumentParser
from pathlib import Path
import re

from check_layers import CONTROLS, CORNERS, DIGITS, marginals
from check_mixed import audit_residual, verify_words
from convert import initial, project
from extended_check import transformations


def compact(name, expected, shared=None):
    report = Path(name+'.log').read_text().splitlines()[-1]
    m = re.fullmatch(r'bases (\d+) direct 144 remaining orbits (\d+) retained (\d+)', report)
    assert m, report
    bases, orbits, retained = map(int, m.groups())
    assert retained == orbits and (bases-CONTROLS)*CORNERS == expected
    path = Path(name+'.txt')
    assert path.stat().st_size == 73*orbits
    previous = b''
    result = set()
    with path.open('rb') as source:
        for row in source:
            assert row > previous and DIGITS.fullmatch(row)
            previous = row
            if shared is None or row in shared:
                result.add(row)
    return orbits, result


def receipt(name, n):
    rows = Path(name+'-transfer.log').read_text().splitlines()
    assert len(rows) == 7
    assert rows[1].startswith('open-orbit9-repeat-away-counts15-96.bin ')
    assert rows[4].startswith(f'representatives {n} spatial tests {11520*n} visited_side_endpoints ')
    m = re.fullmatch(r'partial candidates (\d+) additional covered (\d+)', rows[5])
    assert m
    candidates, extra = map(int, m.groups())
    left = Path(name+'-left.txt').read_bytes().splitlines()
    assert rows[6] == f'union left {len(left)}' and len(left) == candidates-extra
    return rows, candidates, left


def main(last):
    layers = range(12, last+1)
    counts = marginals(layers)
    group = transformations()
    rotations = [tail for _, tail, col in group if col[:60] == bytes(range(60))]
    assert len(rotations) == 12
    for name, previous, size in [('rep32', 'fold32-lazy', 159805440-CONTROLS*CORNERS),
                                 ('repeleven', 'mixed', counts['mixed'])]:
        n, _ = compact(name, size)
        report, candidates, left = receipt(name, n)
        old = Path(previous+'-transfer.log' if previous == 'mixed' else previous+'.log')
        old = old.read_text().splitlines()
        assert old[:4] == report[:4] and old[-2:] == report[-2:]
        assert old[4].split()[5] == str(n*11520)
        assert left == Path(previous+'-left.txt').read_bytes().splitlines()
        print(name, 'tests', n*11520, 'partial', candidates, 'left', len(left),
              'endpoints', old[4].split()[-1], 'to', report[4].split()[-1])
    n, reps = compact('rep48', counts['fold48'])
    folded = set(Path('fold48.txt').read_bytes().splitlines(keepends=True))
    assert len(folded) == CONTROLS+12*n and reps <= folded
    seen = set()
    for row in reps:
        x = project([c-48 for c in row[:-1]])
        assert x[:24] == initial[:24]
        seen.add(min(bytes(r(x[24:])) for r in rotations))
    assert len(seen) == n
    old = Path('layers.log').read_text().splitlines()
    total, = [int(row.split()[1]) for row in old if row.startswith('union ')]
    assert total == 379425600000
    print('previous through 11', total)
    prior = set()
    residual = audit_residual('mixed',group)
    for i in layers:
        name = f'repmin{i}'
        marginal = counts[f'min{i}']
        n, shared = compact(name, marginal, reps)
        _, candidates, _ = receipt(name, n)
        assert prior.isdisjoint(shared)
        prior.update(shared)
        overlap = 0
        for row in shared:
            x = project([c-48 for c in row[:-1]])
            orbit = {bytes(tail(x[24:])).translate(col) for _,tail,col in group}
            assert 576 % len(orbit) == 0
            overlap += CORNERS * len(orbit)
        assert 0 <= overlap <= marginal
        total += marginal-overlap
        print(name, 'partial', candidates, 'marginal', marginal, 'shared reps', len(shared),
              'overlap', overlap, 'added', marginal-overlap, 'cumulative', total)
        residual.update(audit_residual(name,group))
    verify_words(residual)
    print('union',total)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('last', type=int, choices=range(11,33))
    main(parser.parse_args().last)
