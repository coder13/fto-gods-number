"""Independently check the noncorner reduction on the native 60-site action."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from convert import project, initial
from join_data import action


def read(path):
    with path.open() as f:
        for line in f:
            s = project(list(map(int, line.strip())))
            assert s[:24] == initial[:24]
            yield s[24:]


def main(limit):
    group = list(action())
    assert len(group) == 576
    sites = bytes(range(60))
    fixed = {i for i, (_, _, _, p, c) in enumerate(group)
             if all(c[j] == j for j in range(60)) and set(p(sites)[24:]) == set(range(24,60))}
    assert len(fixed) == 12
    direct = set(read(Path('deep0-bases.txt')))
    table = Path(f'fold{limit}.txt')
    selected = set(read(table))
    assert len(selected)*73 == table.stat().st_size and len(direct) == 144 and direct <= selected
    remaining = selected - direct
    reconstructed = direct.copy()
    n = 0
    while remaining:
        s = initial[:24] + remaining.pop()
        orbit, orientations = set(), set()
        for i, (_, _, _, p, c) in enumerate(group):
            image = bytes(p(s)[24:]).translate(c)
            orbit.add(image)
            if i in fixed:
                orientations.add(image)
        assert 576 % len(orbit) == 0 and reconstructed.isdisjoint(orbit)
        assert orientations == orbit & selected
        remaining.difference_update(orientations)
        reconstructed.update(orbit)
        n += 1
    total = len(reconstructed)
    for x in read(Path(f'deep{limit}-bases.txt')):
        reconstructed.remove(x)
    assert not reconstructed
    print('limit', limit, 'orbits', n, 'kept', len(selected), 'reconstructed', total,
          'positions', total * 960)
    out = Path(f'fold{limit}-expanded.txt').read_bytes()
    assert out == Path('seven16-transport-left.txt').read_bytes()
    print('same residual', len(out.splitlines()), 'sha256', sha256(out).hexdigest())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('limit', type=int)
    main(parser.parse_args().limit)
