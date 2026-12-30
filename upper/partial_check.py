"""Test requested shifts on the partial rows of a multi-anchor GPU run.

Reads the request directory produced by anchors --requests, the GPU counts
and the .partial file alongside them. A successful request is a coverage
calculation. A physical word must still be recovered and replayed separately.
"""
from argparse import ArgumentParser
from collections import defaultdict
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import iter_unpack

C = 11520
H = 81*C
N = 27*369600


def mapped(path):
    with path.open('rb') as file:
        return mmap(file.fileno(), 0, access=ACCESS_READ)


def test(folder, path):
    requests = list(iter_unpack('<II', (folder/'queries.bin').read_bytes()))
    targets = defaultdict(list)
    for j, (key, h) in enumerate(requests):
        assert key < N and h < H
        targets[key].append((j, h))
    assert len(set(requests)) == len(requests)
    counts = memoryview(mapped(path)).cast('I')
    data = memoryview(mapped(Path(str(path)+'.partial'))).cast('I')
    rel = mapped(Path('relative.bin'))
    assert len(counts) == 4*N and tuple(data[:3]) == (0x31545250, N, 96)
    assert rel[:4] == b'REL1' and len(rel) == 4+2*C*(24+C)+H
    corners = memoryview(rel)[4+2*C*24:-H].cast('H')
    dist = memoryview(rel)[-H:]
    diff = [[sum(((b//p-a//p) % 3)*p for p in (1,3,9,27))
             for b in range(81)] for a in range(81)]
    whole = {j for j, (key, _) in enumerate(requests) if counts[4*key] == 0}
    extra = set()
    pos, last, entries, paths = 3, -1, 0, 0
    while pos < len(data):
        key, n = data[pos], data[pos+1]
        pos += 2
        assert last < key < N and 0 < n <= 96 and pos+n <= len(data)
        assert 0 < counts[4*key] < H and counts[4*key+3] == data[pos] >> 20
        last = key
        entries += 1
        paths += n
        if key in targets:
            row = data[pos:pos+n].tolist()
            assert row == sorted(set(row))
            for x in row:
                assert 12 <= x >> 20 <= 16 and x % (1<<20) < H
            for j, h in targets[key]:
                e, c = divmod(h, C)
                for x in row:
                    a, b = divmod(x % (1<<20), C)
                    delta = 81*corners[b*C+c]+diff[a][e]
                    if (x >> 20)+dist[delta] <= 22:
                        extra.add(j)
                        break
        pos += n
    assert pos == len(data) and entries == sum(0 < x < H for x in counts[::4])
    assert not (whole & extra)
    seen = defaultdict(set)
    for line in (folder/'sources.txt').read_text().splitlines():
        raw, side, word, sym, index = line.split()
        seen[raw].add(int(index))
    assert set().union(*seen.values()) == set(range(len(requests)))
    print(path.name, 'partial keys', entries, 'witnesses', paths)
    print('requests', len(requests), 'full', len(whole), 'additional', len(extra))
    print('starts', len(seen), 'unresolved using full keys', sum(whole.isdisjoint(q) for q in seen.values()),
          'unresolved including partial', sum((whole | extra).isdisjoint(q) for q in seen.values()))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('counts', type=Path, nargs='+')
    args = parser.parse_args()
    for path in args.counts:
        test(args.folder, path)
