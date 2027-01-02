"""Count the 36-site bases covered by RareJoin.nearby through two moves.

Use committed Lean data only. Counts concern distinct bases, without
combining any other catalogues. Run python3 -B upper/rare_neighborhood.py.
"""
from hashlib import sha256
from operator import itemgetter
import re

from check_words import SRC
from convert import rows
from fibre_words import group


def main():
    data = (SRC / 'Rare29Tiles.lean').read_text()
    names = re.search(r'def selected : List Tile := \[(.*)\]', data)[1].split(', ')
    assert len(set(names)) == len(names) == 11
    symmetries = group()
    layer = set()
    for name in names:
        tile = (SRC / 'Tiles' / f'{name}.lean').read_text()
        row = int(re.search(r'Tile := ⟨(0x[0-9a-f]+),', tile)[1], 16)
        base = row.to_bytes(60, 'little')[24:]
        for _, permute, translate, _, _ in symmetries:
            layer.add(bytes(permute(base)).translate(translate))
    assert len(layer) == 1512
    moves = []
    for m, row in enumerate(rows[:16]):
        assert sorted(row[24:]) == list(range(24, 60))
        assert all(rows[m ^ 8][row[i]] == i for i in range(24, 60))
        moves.append(itemgetter(*(i - 24 for i in row[24:])))
    seen = set()
    print('radius bound new_bases cumulative_bases cumulative_fixed_corner layer_sha256')
    for radius in range(3):
        assert not seen.intersection(layer)
        seen.update(layer)
        digest = sha256(b''.join(sorted(layer))).hexdigest()
        print(radius, 29 + radius, len(layer), len(seen), 960 * len(seen), digest)
        if radius < 2:
            layer = {bytes(turn(x)) for turn in moves for x in layer} - seen


if __name__ == '__main__':
    main()
