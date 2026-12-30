"""Replay the hard rows and reconcile the published route and transfer logs.

An optional data directory enables comparisons to the actual transfer exports.
This checks the *results* of the enumeration. It does not verify the GPU code.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import sys
from check_words import SRC, unpack
from convert import initial, project
from extended_check import transformations

data = Path(__file__).parent / 'results'


def rows(name):
    return (data / name).read_text().splitlines()


def census():
    def hist(name):
        return [list(map(int, s.split())) for s in rows(name) if s[0].isdigit()]
    full = hist('routes32.log')
    assert full[:13] == hist('routes.log') and len(full) == 33
    multi = rows('multiplicity.log')[1:]
    for i, (j, labels, outcomes, remaining) in enumerate(full):
        assert i == j and [i, labels] == list(map(int, multi[i].split()[:2]))
        assert 0 <= remaining <= outcomes and outcomes % 960 == 0
    raw = (SRC / 'Mass.lean').read_text().split('def histogram : List Nat := [')[1].split(']')[0]
    counts = [int(x) for x in re.findall('[0-9]+', raw)]
    assert counts == [r[3] if r[0] > 12 else 0 for r in full]
    print('outside previous direct sets', sum(counts), 'deficit',
          sum((33-i)*n for i, n in enumerate(counts)))
    assert sum(counts) == 156556800
    for cap, name in [(12,'away'), (27,'deep27'), (32,'deep32')]:
        log = rows(name + '-transfer' + ('16' if cap == 12 else '') + '.log')
        num = sum(r[2] for r in full[:cap+1])
        assert log[3].startswith(f'bases {num//960} prior 138240 eligible {num-138240} ')
        for result in log[4:6]:
            f = result.split()
            assert int(f[2])+int(f[6]) == num-138240
        assert int(log[6].split()[-1]) == int(log[5].split()[-1])
        print('through', cap, 'starts', num, 'left', log[6].split()[-1])


def main():
    census()
    g = transformations()
    total = set()
    lengths = Counter()
    raw = rows('deep32-reps.txt')
    assert len(raw) == 353
    for line, (s, n) in zip(raw, unpack('Survivors'), strict=True):
        x, size = line.split()
        assert s == project(list(map(int,x))) and s[:4] == initial[:4]
        orbit = set()
        for head, tail, colors in g:
            corner = bytes(head(s[:24])).translate(colors)
            if corner[:4] == initial[:4]:
                orbit.add(corner + bytes(tail(s[24:])).translate(colors))
        assert len(orbit) == int(size) and not orbit.intersection(total) and s in orbit
        total.update(orbit)
        lengths[n] += 1
    assert len(total) == 13410
    print('representatives',len(raw),'distinct positions',len(total),'lengths',sorted(lengths.items()))
    print('sha256 of sorted native survivors',sha256(b''.join(sorted(total))).hexdigest())
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
        for name, count in [('away',12996), ('deep27',13398), ('deep32',13410)]:
            path = root / (name+'-left'+('16' if name=='away' else '')+'.txt')
            positions = {project(list(map(int,x))) for x in path.read_text().splitlines()}
            assert len(positions) == count and positions <= total
        print('all three survivor exports match')


if __name__ == '__main__':
    main()
