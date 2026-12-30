"""Compare exact lists of starts left over by two corner lookup methods."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path


def residual(name):
    raw = Path(name+'-left.txt').read_bytes()
    lines = raw.splitlines()
    result = set(lines)
    assert len(lines) == len(result)
    assert all(len(line) == 72 and set(line) <= set(b'01234567') for line in result)
    return result


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('name', help='run prefix, for example seven15')
    args = parser.parse_args()
    for suffix in ('.log', '-left.txt'):
        raw = Path(args.name+'-transport'+suffix).read_bytes()
        assert raw == Path(args.name+'-transfer'+suffix).read_bytes()
        print(suffix, 'identical', 'sha256', sha256(raw).hexdigest())
    old, repeat, merged = map(residual, ('deep32','repeat','merged'))
    assert (len(old),len(repeat),len(merged)) == (13410,11070,10998)
    assert merged < repeat < old
    current = residual(args.name+'-transport')
    line = Path(args.name+'-transport.log').read_text().splitlines()[-1]
    assert line == f'union left {len(current)}'
    print('current', len(current), 'older intersection', len(merged),
          'only current misses', len(current-merged), 'only older misses', len(merged-current))
    print('joint residual', len(current & merged), 'outside direct list', len((current & merged)-old))
