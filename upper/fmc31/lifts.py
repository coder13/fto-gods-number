"""Produce fixed-corner starts to feed unchanged to anchors --probe31."""
from pathlib import Path
import sys
from operator import itemgetter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import convert
import stickers32 as geo

TURN = {convert.move(name): itemgetter(*p) for name, p in geo.moves().items()}
FRAME = list(geo.frames())
INITIAL = bytes(range(72))


def moves(w):
    return [int(v, 16) for v in w]


def play(x, w):
    for m in w:
        x = TURN[m](x)
    return bytes(x)


def templates(path):
    result = {}
    for line in path.read_text().splitlines():
        q, b, prefix, cap, down = line.split()
        q, b = int(q), int(b)
        w = moves(prefix)
        assert cap == '1' and down == '1'*9 and w[-1] == b and len(w) == 9
        assert b not in result.setdefault(q, {})
        result[q][b] = w
    assert len(result) == 4 and all(len(x) == 8 for x in result.values())
    return result


def lift_tables(t):
    # Undo the chosen entrance, then rotate to the reference corner.
    form = {}
    for q, group in t.items():
        for b, prefix in group.items():
            action = play(INITIAL, [m ^ 8 for m in prefix[::-1]])
            assert play(action, prefix) == INITIAL
            form[q, b] = []
            for r in FRAME:
                p = [action[i] for i in r]
                form[q, b].append((p[0], p[27], itemgetter(*p)))
    return form


def lift(x, views):
    # (+x) has its four stickers at local index 0 on faces 0,1,2,3.
    for a, b, rotate in views:
        if x[a] == 48 and x[b] == 51:
            start = bytes(rotate(x))
            assert start[:28:9] == b'0123'
            return start
    raise ValueError('no frame')


def build(directory, depth):
    t = templates(directory/'templates.tsv')
    views = lift_tables(t)
    seen = set()
    n = 0
    with (directory/f'search{depth}.tsv').open() as src, (directory/'starts.tsv').open('wb') as out:
        for line in src:
            q, c, packed, raw, *hits = line.split()
            x = raw.encode()
            for b in t[int(q)]:
                n += 1
                key = lift(x, views[int(q), b])
                if key not in seen:
                    seen.add(key)
                    out.write(key + b'\n')
    print('contexts', n, 'distinct fixed-corner lifts', len(seen))
    assert n == 73_203*8


if __name__ == '__main__':
    build(Path(sys.argv[1]), int(sys.argv[2]))
