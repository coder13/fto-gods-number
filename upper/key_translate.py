"""Compare seven/key*-12.bin and new13-1-11.bin against Chen counts.

Run from data/upper. Optionally supply another depth-13 counts file.
The first symmetry listed per ring is used. Equivalent choices differ
by a stabilizer of the Chen slot. Move strings use one byte per move.
"""
from argparse import ArgumentParser
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import Struct

from convert import native
from families import orbits
from join_data import B
from key_pages import unpack
from key_translate_test import check
from projection_test import N_KEYS, RANK_OFFSET, SYM_OFFSET

PRIOR = Struct('<12sQQB')
NEW = Struct('<B12sQQBI')
FACES = [native[f] for f in (1, 2, 4, 7)]
ORDER = [B.index(36 + 3*f + i) for f in FACES for i in range(3)]
COLOUR = bytes(FACES.index(i-36) if i-36 in FACES else 255 for i in range(256))


def mapped(path):
    with path.open('rb') as f:
        return memoryview(mmap(f.fileno(), 0, access=ACCESS_READ)).cast('I')


def main(path, folder, compare):
    anchor = mapped(Path('anchors.bin'))
    ranks = anchor[RANK_OFFSET:SYM_OFFSET]
    sym = anchor[SYM_OFFSET:]
    counts = mapped(path)
    assert anchor[0] == 0x414e4331 and len(counts) == 27 * N_KEYS * 4
    assert len(sym) == 24 * N_KEYS

    def rank(b):
        packed = sum(COLOUR[b[t]] << (2*j) for j, t in enumerate(ORDER))
        return ranks[packed]

    slots = [i for i, (mask, _, _) in enumerate(orbits()) if mask == 526334]
    tables = {}
    seen = bytearray(27 * N_KEYS)
    # Infer the slot and conjugation from a sample, then verify the entire
    # bijection and every shortest depth through 12 in both directions.
    for k in range(1, 12):
        keys = (folder / f'key{k}-12.bin').read_bytes()
        ways = [(i, j) for i in slots for j in range(24)]
        for b, _, w, _ in PRIOR.iter_unpack(keys[:PRIOR.size*500]):
            r = rank(b)
            depth = len(unpack(w))
            ways = [(i, j) for i, j in ways
                    if counts[4*(i*N_KEYS + sym[j*N_KEYS+r])+3] == depth]
        print('ring', k, 'slot/symmetry', ways)
        i, j = ways[0]
        table = sym[j*N_KEYS:(j+1)*N_KEYS]
        assert len(set(table)) == N_KEYS and max(table) < N_KEYS
        tables[k] = i, table
        for b, _, w, _ in PRIOR.iter_unpack(keys):
            p = i*N_KEYS + table[rank(b)]
            assert not seen[p] and counts[4*p+3] == (w.bit_length()-1)//4 <= 12
            seen[p] = 1
    assert sorted(i for i, _ in tables.values()) == slots
    print('prior', sum(seen))
    print('ring colours slot rank shift solution frame remaining GPU_depth')
    missing = {}
    raw = (folder / 'new13-1-11.bin').read_bytes()
    for k, b, shift, w, f, m in NEW.iter_unpack(raw):
        i, table = tables[k]
        r = table[rank(b)]
        p = i*N_KEYS + r
        assert seen[p] != 1
        seen[p] = 2
        depth = counts[4*p+3]
        if depth != 13:
            assert depth == 17 and p not in missing and f == 0 and m == 2489
            missing[p] = bytes(move ^ 8 for move in unpack(w)[::-1])
            print(k, b.hex(), i, r, unpack(shift).hex(), unpack(w).hex(), f, m, depth)
    extra = []
    for i in slots:
        for p in range(i*N_KEYS, (i+1)*N_KEYS):
            depth = counts[4*p+3]
            assert (depth <= 12) == (seen[p] == 1)
            if depth == 13:
                if seen[p] != 2:
                    extra.append((i, p % N_KEYS))
    print('native new', seen.count(2), 'native only', len(missing), 'GPU only', len(extra))
    if compare:
        for i, rank in extra:
            print('GPU-only key', i, rank)
        return
    assert not extra, extra[:10]
    if missing:
        check(missing.values())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('counts', type=Path, nargs='?',
                        default=Path('seven-repeat-away-counts13-96.bin'))
    parser.add_argument('--folder', type=Path, default=Path('seven'))
    parser.add_argument('--compare', action='store_true',
                        help='list both differences instead of testing the original seven-turn rule')
    args = parser.parse_args()
    main(args.counts, args.folder, args.compare)
