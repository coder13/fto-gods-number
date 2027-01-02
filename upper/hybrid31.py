"""Audit the additional captures from hybrid31.cu, inside the sample directory."""
from hashlib import sha256
from pathlib import Path

from refine_blocks import validate


def rows(name):
    return [tuple(map(int, line.split())) for line in Path(name).read_bytes().splitlines()]


def main():
    assert __debug__
    limit = 50000
    short = rows('short.fast')
    marginals = {k: v for k, _, v in short}
    assert len(marginals) == len(short) == 4096
    large = rows('all.fast')
    slots = [k for k, _, _ in large]
    assert len(set(slots)) == len(slots)
    assert slots == [r[0] for r in rows('short.open')]
    old = {r[0] for r in rows('all.open')}
    assert old <= set(slots)
    both = rows('mix.rows')
    assert len(both) == len(slots)
    selected = []
    direct = 0
    for (k, n, v), (key, x, a, b) in zip(large, both):
        assert key == k and v == a and marginals[k] == x
        assert 0 <= b <= a and (b == a if x == -1 else b <= x)
        if min(960*369600 if x == -1 else x, a) > limit:
            assert k in old
            direct += b == 0
            selected.append(f'{k} {n} {b}\n')
        else:
            # Skip rows already eligible for either separate refinement.
            # The sentinel is only used for selection in the replay.
            selected.append(f'{k} {n} {limit+1}\n')
    Path('mix.fast').write_text(''.join(selected))
    print('matched', len(slots), 'marginals, new zeros', direct,
          'rows sha256', sha256(Path('mix.rows').read_bytes()).hexdigest())
    def file(tag, suffix):
        return Path('all.plans' if suffix == 'plans' else tag+'.'+suffix)
    _, passed, _, good = validate('mix', limit, path=file, slots=slots,
                                  family='all', failures=170783, cap=32)
    extra = {k for k, in rows('mix.passed')}
    assert extra <= old and len(extra) == passed == good+direct
    print('sample', len(short), 'additional', passed, 'covered', len(short)-len(old-extra),
          'inconclusive', len(old-extra))


if __name__ == '__main__':
    main()
