"""Prepare the native 14-turn extension in data/upper, after both 13-turn runs."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import Struct

from long13_pages import index, ROW

KEY = Struct('<12sQ')
out = Path('fourteen')
out.mkdir(exist_ok=True)


def link(source):
    path = out / source.name
    if not path.exists():
        path.symlink_to(Path('..') / source)
    assert path.samefile(source)


def run(folder, lo, hi, size):
    path = Path(folder) / f'new13-{lo}-{hi}.bin'
    with path.open('rb') as f, mmap(f.fileno(), 0, access=ACCESS_READ) as data:
        by_ring = index(data)
        assert sorted(by_ring) == list(range(lo, hi+1))
        assert sum(map(len, by_ring.values())) == size
        print(path, len(data), sha256(data).hexdigest(), flush=True)
        total = 0
        for k in sorted(by_ring):
            link(Path(folder) / f'key{k}-12.bin')
            keys = by_ring[k]
            n = 0
            rows = bytearray()
            for b, (i, j) in sorted(keys.items()):
                a = ROW.unpack_from(data, i * ROW.size)[2] if i == j else 0
                n += a != 0
                rows.extend(KEY.pack(b, a))
            (out / f'unpaired{k}.bin').write_bytes(rows)
            print(k, len(keys), n, sha256(rows).hexdigest(), flush=True)
            total += n
        return total


if __name__ == '__main__':
    link(Path('native-key.bin'))
    short = run('seven', 1, 11, 1176863)
    long = run('long13', 12, 26, 1549938)
    assert long == 1549938 - 956707
    print('single corner class', short, long, short + long)
