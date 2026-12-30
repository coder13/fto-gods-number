"""Cross-check the CUDA nibbles against the independently built CPU table.

Supply the 128-byte header of phase1.bin from the reference CPU traversal.
Reconstruct all data bytes from the CUDA descent ranks alone. The stored
header checksum is reused, so we require an exact SHA-256 match on the
whole result before publishing it. Run in the GPU results directory.
"""
from hashlib import sha256
from pathlib import Path
from struct import unpack
import sys

LEVELS = (27, 157, 1821, 19736, 214719, 2335758, 24990693, 249435122,
          1697755845, 2127853753, 25085166, 3)
REFERENCE = 'cbb5c2d90f9989631304a2c58f6587bf5ffac7bf23162e301156580e11e7b5ba'


def main(header, ranks, result):
    raw = header.read_bytes()
    magic, n, count, *rest = unpack('<8s15Q', raw)
    if (magic, n, count, tuple(rest[:-1])) != (b'FTOPRUN2', sum(LEVELS), 12, LEVELS):
        raise ValueError('unexpected CPU rank header')
    if result.exists() or ranks.stat().st_size != n//2:
        raise ValueError('result exists or wrong rank file size')
    table = bytes(255 if x & 15 >= 12 or x >> 4 >= 12 else
                  (x & 15) % 3 + 4*((x >> 4) % 3) for x in range(256))
    tmp = result.with_suffix('.packing')
    digest = sha256(raw)
    with ranks.open('rb') as f, tmp.open('xb') as out:
        out.write(raw)
        while chunk := f.read(1 << 21):
            lo = chunk[::2].translate(table)
            hi = chunk[1::2].translate(table)
            if 255 in lo or 255 in hi or len(lo) != len(hi):
                raise ValueError('invalid rank or incomplete word')
            x = int.from_bytes(lo, 'little') | (int.from_bytes(hi, 'little') << 4)
            block = x.to_bytes(len(lo), 'little')
            digest.update(block)
            out.write(block)
    if digest.hexdigest() != REFERENCE:
        raise ValueError('rank residues disagree with CPU table')
    tmp.rename(result)
    print(n, 'rank residues matched', result.stat().st_size, 'bytes')
    print(digest.hexdigest(), result.name)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
