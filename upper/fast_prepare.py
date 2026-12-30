"""Optional native acceleration for row_witness.py, with the same CLI.

From data/upper on a little-endian host:
  mkdir -p fast-prep
  cc -std=c11 -O3 -fPIC -shared ../../upper/fast_prepare.c -o fast-prep/route.so
  python3 -B ../../upper/fast_prepare.py 2 --scratch fast-prep

Only replaces route computation in this process. All input transposition,
comparison, output and coverage checks still use row_witness. Lean checks
the resulting masks as usual, independently of how they were prepared.
"""
from argparse import ArgumentParser
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import sys

import row_witness as witness

PAD = 1 << 19
Buffer = ct.c_uint64 * (4 * PAD // 8)


def read_network(name):
    raw = (witness.ROOT / (name + '.bin')).read_bytes()
    if len(raw) != 43 * (4 + PAD):
        raise ValueError(f'wrong network length for {name}')
    return raw


# Only the generators repeat within a row.
generator = lru_cache(5)(read_network)


def native_route(library):
    if sys.byteorder != 'little':
        raise RuntimeError('native routing requires little-endian words')
    apply = ct.CDLL(str(library.resolve())).apply_network
    apply.argtypes = [ct.POINTER(ct.c_uint64), ct.c_char_p]
    apply.restype = ct.c_int

    def route(steps, planes):
        data = Buffer.from_buffer_copy(b''.join(x.to_bytes(PAD, 'little') for x in planes))
        for name in steps:
            raw = generator(name) if name.startswith('gen') else read_network(name)
            if apply(data, raw):
                raise ValueError(f'invalid swap network for {name}')
        view = memoryview(data).cast('B')
        xs = [int.from_bytes(view[i:i+PAD], 'little') for i in range(0, 4*PAD, PAD)]
        if any(x > witness.ALL for x in xs):
            raise ValueError('route leaked into padding')
        return xs

    return route


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('centre', type=int)
    parser.add_argument('--scratch', type=Path)
    parser.add_argument('--library', type=Path, default=Path('fast-prep/route.so'))
    args = parser.parse_args()
    if not 0 <= args.centre < 1396:
        parser.error('invalid centre')
    witness.route = native_route(args.library)
    witness.check(args.centre, args.scratch)
