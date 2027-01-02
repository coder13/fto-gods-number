"""Extract the sparse suffix of an ordered CPU repair for full sticker replay.

Usage: python3 label_tail.py s4  s4.brf s4.bin  s4.end s4.tailbin  s4.pending s4.b10  s4.p10
Each pair is one initial frontier and its ordered trace. The last file
is the final frontier. Paths of length <=5 were already checked in bulk.
"""
from pathlib import Path
import struct
import sys

import numpy as np

HEADER = struct.Struct('<6I')
GROUP = struct.Struct('<II')
ABSENT = (1 << 64) - 1


def check(ok, what):
    if not ok:
        raise ValueError(what)


def frontier(path):
    with open(path, 'rb') as f:
        *header, n = HEADER.unpack(f.read(HEADER.size))
        check(header[0] == 0x31465242 and header[4] == 22, path)
        groups = {}
        total = 0
        for _ in range(81):
            q, count = GROUP.unpack(f.read(GROUP.size))
            check(q < 37260 and q not in groups and total + count <= n, path)
            groups[q] = np.memmap(path, dtype='<u8', mode='r', shape=(count,),
                                  offset=f.tell()) if count else np.empty(0, dtype='<u8')
            f.seek(8 * count, 1)
            total += count
        check(total == n and f.tell() == Path(path).stat().st_size, path)
    return header, n, groups


def extract(prefix, paths):
    check(len(paths) % 2 == 1 and len(paths) >= 3, 'missing final frontier')
    target, n, groups = frontier(paths[0])
    cut = {q: [] for q in groups}
    trace = []
    missing = None
    for i in range(0, len(paths), 2):
        header, count, rows = frontier(paths[i])
        check(header == target and list(rows) == list(groups), 'frontier types')
        if missing is not None:
            for q, row in rows.items():
                check(np.array_equal(row, missing[q]), 'inconsistent survivors')
        if i == len(paths)-1:
            break
        missing = {q: [] for q in rows}
        path = paths[i+1]
        check(count > 0 and Path(path).stat().st_size == 8*count, path)
        plans = np.memmap(path, dtype='<u8', mode='r')
        offset = 0
        for q, row in rows.items():
            for j in range(0, len(row), 1 << 18):
                chunk = row[j:j+(1 << 18)]
                words = plans[offset:offset+len(chunk)]
                offset += len(chunk)
                for k in np.flatnonzero(((words >> 44) & 15) > 5):
                    code = int(words[k])
                    entry = int(chunk[k])
                    if i == 0:
                        cut[q].append(entry)
                    if code == ABSENT:
                        missing[q].append(entry)
                        continue
                    depth = code >> 44 & 15
                    check(depth <= 11, 'trace depth')
                    trace.append((q, entry >> 32, entry & 0xffffffff,
                                  depth, code ^ (depth << 44)))
        check(offset == count, path)
    size = sum(map(len, cut.values()))
    check(size == count + len(trace), 'unaccounted sparse point')
    with open(prefix + '.cut', 'xb') as stream:
        stream.write(HEADER.pack(*target, size))
        for q, entries in cut.items():
            stream.write(GROUP.pack(q, len(entries)))
            stream.write(np.asarray(entries, dtype='<u8').tobytes())
    with open(prefix + '.trace', 'x') as stream:
        for row in trace:
            print(*row, file=stream)
    print('shape', target[1], 'initial', n, 'after5', size,
          'traced', len(trace), 'remaining', count)


if __name__ == '__main__':
    extract(sys.argv[1], sys.argv[2:])
