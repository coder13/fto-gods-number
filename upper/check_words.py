"""Recompute native coverage directly from the committed Lean word modules.

No CUDA output or local solver cache is required. Optionally give the data
directory to compare with physical lists from exceptions.rs. Run in a normal
Python interpreter with assertions enabled.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import sys

from convert import apply, frames, initial, project, rows
from extended_check import corners, transformations

SRC = Path(__file__).resolve().parents[1] / "lean" / "Fto"


def unpack(name, with_word=False, folder="Words"):
    index = (SRC / (name + ".lean")).read_text()
    names = re.search(r"def batches : List Batch := \[(.*)\]", index)[1].split(", ")
    n = 0
    for module in re.findall(r"^import Fto\." + re.escape(folder) + r"\.(\w+)$", index, re.M):
        text = (SRC / folder / (module + ".lean")).read_text()
        assert f'namespace Fto.Sliced.{name}\n' in text
        for block in text.split('def B')[1:]:
            if 'Start : Rows' in block:
                sites = re.findall(r"\| (\d+) => 0x([0-9a-f]+)", block)
                assert [int(i) for i, _ in sites] == list(range(60))
                assert block.startswith(names[n][1:] + 'Start : Rows')
                continue
            assert block.startswith(names[n][1:] + ' : Batch')
            count = int(re.search(r'⟨(\d+), ' + names[n] + 'Start,', block)[1])
            data = [bytes.fromhex(col)[::-1] for _, col in sites]
            data.extend(bytes.fromhex(col)[::-1] for col in re.findall(r"0x([0-9a-f]+)", block))
            assert 61 <= len(data) <= 93 and all(len(col) == count for col in data)
            for lane in zip(*data):
                state = bytes(lane[:60])
                word = bytes(lane[61:]).rstrip(b'\xff')
                assert lane[60] < 12 and all(m < 16 for m in word)
                x = state
                for m in word:
                    x = apply(x, rows[m])
                assert x == frames[lane[60]]
                yield (state, word, lane[60]) if with_word else (state, len(word))
            n += 1
    assert n == len(names)


def main():
    ids, group = corners(), transformations()
    action = {}
    for x in ids:
        ts = []
        for head, tail, colors in group:
            y = bytes(head(x)).translate(colors)
            if y[:4] == initial[:4]:
                ts.append((1 << ids[y], tail, colors))
        assert len(ts) == 48
        action[x] = ts
    bases = {}
    seen = set()
    for name, count, weight, file in [('Extended',100540,4780800,'extended.txt'),
                                      ('Remaining',56714,2695680,'remaining.txt')]:
        sizes, lengths = Counter(), Counter()
        digest = sha256()
        check = None
        if len(sys.argv) > 1:
            check = {}
            for line in (Path(sys.argv[1]) / file).read_text().splitlines():
                raw, size = line.split()
                check[project(list(map(int,raw)))] = int(size)
            assert len(check) == count
        for state, length in unpack(name):
            assert state[:4] == initial[:4] and state not in seen
            seen.add(state)
            digest.update(state)
            tail = state[24:]
            orbit = {(bytes(perm(tail)).translate(col), bit)
                     for bit, perm, col in action[state[:24]]}
            if check is not None:
                assert check.pop(state) == len(orbit)
            for y, bit in orbit:
                old = bases.get(y, 0)
                assert not (old & bit)
                bases[y] = old | bit
            sizes[len(orbit)] += 1
            lengths[length] += 1
        assert not check and sum(sizes.values()) == count
        assert sum(k*v for k,v in sizes.items()) == weight
        print(name, count, 'canonical positions', weight, 'orbit sizes', sorted(sizes.items()))
        print('lengths', sorted(lengths.items()))
        print('sha256 of native starting rows in order', digest.hexdigest())
    assert len(seen) == 157254 and len(bases) == 7788
    assert all(v == (1<<960)-1 for v in bases.values())
    print('distinct representatives',len(seen),'complete bases',len(bases),
          'canonical positions',len(bases)*960)
    print('sha256 of sorted 36-byte base rows',sha256(b''.join(sorted(bases))).hexdigest())


if __name__ == '__main__':
    main()
