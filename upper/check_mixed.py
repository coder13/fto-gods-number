"""Audit the mixed (11,10) join and the exact pointwise residual in native coordinates."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from check_words import SRC
from check_fold import read
from convert import initial, project, frames, move_maps
from extended_check import transformations


def verify_words(states):
    text = (SRC/'SharedRoutes.lean').read_text().split('def startsStart : Rows')[1]
    text = text.split('theorem startsChecked')[0]
    columns = [bytes.fromhex(col)[::-1] for col in re.findall('0x([0-9a-f]+)', text)]
    assert len(columns) == 93 and all(len(c) == 4230 for c in columns)
    lengths = Counter()
    matches = []
    for i, lane in enumerate(zip(*columns)):
        x = bytes(lane[:60])
        if x not in states:
            continue
        word = bytes(lane[61:]).rstrip(b'\xff')
        for m in word:
            assert m < 16
            x = bytes(move_maps[m](x))
        assert x == frames[lane[60]]
        matches.append(i)
        lengths[len(word)] += 1
    assert len(matches) == len(states)
    print('shared rows', matches, 'lengths', sorted(lengths.items()))


def audit_residual(name, group):
    raw = Path(name+'-left.txt').read_bytes().splitlines()
    starts = {project([x-48 for x in s]) for s in raw}
    assert len(starts) == len(raw) and all(s[:4] == initial[:4] for s in starts)
    images = {bytes(head(s[:24])).translate(col)+bytes(tail(s[24:])).translate(col)
              for s in starts for head, tail, col in group}
    fixed = {s for s in images if s[:4] == initial[:4]}
    data = Path(name+'-expanded.txt').read_bytes()
    assert fixed == {project([x-48 for x in row]) for row in data.splitlines()}
    assert len(fixed) == len(data.splitlines())
    print(name, 'retained', len(starts), 'expanded', len(fixed), 'sha256', sha256(data).hexdigest())
    return fixed


def main():
    group = transformations()
    rotations = [tail for _, tail, col in group if col[:60] == bytes(range(60))]
    assert len(rotations) == 12
    direct = set(read(Path('deep0-bases.txt')))
    rows = set(read(Path('mixed.txt')))
    assert len(rows)*73 == Path('mixed.txt').stat().st_size and len(direct) == 144
    assert direct <= rows
    rows -= direct
    seen, counts = set(), Counter()
    while rows:
        row = rows.pop()
        orientations = {bytes(tail(row)) for tail in rotations}
        assert len(orientations) == 12
        for x in orientations - {row}:
            rows.remove(x)
        orbit = {bytes(tail(row)).translate(col) for _,tail,col in group}
        assert 576 % len(orbit) == 0 and direct.isdisjoint(orbit)
        rep = min(orbit)
        assert rep not in seen
        seen.add(rep)
        counts[len(orbit)] += 1
    total = sum(k*v for k,v in counts.items()) * 960
    assert total == 2*20576747520
    print('orbits', len(seen), 'weights', sorted(counts.items()), 'positions', total)
    residual = audit_residual('mixed', group)
    assert residual == audit_residual('fold32-lazy', group)
    assert len(residual) == 12
    verify_words(residual)


if __name__ == '__main__':
    main()
