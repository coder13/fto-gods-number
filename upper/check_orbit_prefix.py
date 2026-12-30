"""Compare the 27 compressed rows against every shorter table."""
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack_from

Q = 37260
OFF = 12 + 4*(Q*(1+81+24) + 24*256)
START = OFF + 4*28


def table(n):
    with Path(f'orbit-jumps{n}.bin').open('rb') as f:
        data = mmap(f.fileno(), 0, access=ACCESS_READ)
    magic, count, rows = unpack_from('<III', data)
    offsets = unpack_from('<28I', data, OFF)
    assert magic == 0x51465430+n and rows == 27
    assert offsets[0] == 0 and offsets[-1] == count
    assert len(data) == START + count*8
    assert offsets[1] == 0 and all(a < b for a, b in zip(offsets[1:], offsets[2:]))
    return data, offsets


def compare(short, long):
    x, a = table(short)
    y, b = table(long)
    assert x[8:OFF] == y[8:OFF]
    for i in range(27):
        end = b[i] + a[i+1] - a[i]
        assert end <= b[i+1]
        assert x[START+8*a[i]:START+8*a[i+1]] == y[START+8*b[i]:START+8*end]
        if end < b[i+1]:
            assert (unpack_from('<I', y, START+8*end)[0] >> 16) & 15 > short
    print('through', short, 'in', long, 'identical rows', 27, 'paths', a[-1])


if __name__ == '__main__':
    compare(7, 9)
    compare(7, 10)
    compare(9, 10)
