"""Transpose a selection of 4-bit rows in ranks.bin into four rank bit planes.

From data/upper run python3 -B ../../upper/plane_rows.py 0 135. Each
1478400-byte output contains four consecutive little-endian natural numbers.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

PLANE = 369600
ROW = PLANE * 4
LUT = [bytes(((x >> d) & 1) | (((x >> (4+d)) & 1) << 1) for x in range(256))
       for d in range(4)]
BITS = int.from_bytes(b'\x01'*PLANE,'little')


def transpose(raw):
    assert len(raw) == ROW
    chunks = [raw[j::4] for j in range(4)]
    planes = [sum(int.from_bytes(x.translate(lut),'little') << (2*j)
                  for j, x in enumerate(chunks)) for lut in LUT]
    # Recover every nibble from the transposed data, including the last lane.
    for j, x in enumerate(chunks):
        expect = sum((((p >> (2*j)) & BITS) << d) | (((p >> (2*j+1)) & BITS) << (4+d))
                     for d,p in enumerate(planes))
        assert expect.to_bytes(PLANE, 'little') == x
    return b''.join(p.to_bytes(PLANE,'little') for p in planes)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('rows', nargs='+', type=int)
    args = parser.parse_args()
    path = Path('ranks.bin')
    assert path.stat().st_size == 1396*ROW
    dest = Path('bitroute')
    dest.mkdir(exist_ok=True)
    with path.open('rb') as f:
        for i in args.rows:
            assert 0 <= i < 1396
            f.seek(i * ROW)
            raw = f.read(ROW)
            result = transpose(raw)
            print(i, 'rank-row', sha256(raw).hexdigest(), 'planes', sha256(result).hexdigest())
            (dest/f'row{i}.bin').write_bytes(result)


if __name__ == '__main__':
    main()
