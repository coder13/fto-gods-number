"""Reconcile compact receipts and independently unpack the final Lean words.

Run with an extracted evidence32 directory, or without arguments for the
committed copy. Does not recompute the GPU counts or prove the phase-two input.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

import check_words
from convert import record

N, WIDTH = 25085166, 32768
BASE = Path(__file__).resolve().parent


def duplicates(path):
    """Store only repeated occurrences. Input is data/upper/uniform-runs."""
    seen = {}
    pos = 0
    lo = 0
    while lo < 766:
        hi = {0: 2, 26: 33}.get(lo, min(lo+8, 766))
        for row in (path/f'a{lo}-{hi}.starts').read_bytes().splitlines(keepends=True):
            slot, state = row.split()
            if state in seen:
                idx, original = seen[state]
                assert original == row
                print(pos, idx)
            else:
                seen[state] = len(seen), row
            pos += 1
        lo = hi


def check(root):
    def lines(name):
        return (root / name).read_text().splitlines()

    def digest(data):
        return sha256(data).hexdigest()

    def hashes(data):
        result = {}
        for line in data:
            h, name = line.split()
            assert name not in result and re.fullmatch('[a-f0-9]{64}', h)
            result[name] = h
        return result

    raw = hashes(lines('raw.sha256'))
    baseline = hashes((BASE/'results/run32-reference.sha256').read_text().splitlines())
    assert len(baseline) == 3017 and baseline.items() <= raw.items()
    summary = lines('checkpoint765.log')
    stream = iter(lines('checkpoint765.recheck'))
    entrances = iter(lines('routes766.txt'))
    starts = (root/'pointwise766.starts').read_bytes().splitlines(keepends=True)
    # pointwise.py keeps the first occurrence of each 72-sticker state.
    # Reconstruct *every* occurrence before checking group digests.
    unique = starts
    repeats = [tuple(map(int, s.split())) for s in lines('duplicates.txt')]
    starts = []
    r = j = 0
    for i in range(len(unique)+len(repeats)):
        if r < len(repeats) and repeats[r][0] == i:
            idx = repeats[r][1]
            assert 0 <= idx < j
            starts.append(unique[idx])
            r += 1
        else:
            starts.append(unique[j])
            j += 1
    assert r == len(repeats) and j == len(unique)
    assert digest(b''.join(starts)) == lines('pointwise.log')[1].split()[-1]
    assert digest(b''.join(unique)) == lines('pointwise.log')[0].split()[-1]
    cursor = total = route_count = 0
    tally = Counter()

    def route(tag, n, cap):
        key, plan, witness, count, moves = next(entrances).split()
        assert tag == key and plan == raw[tag+'.plans']
        assert int(count) == n and 0 <= int(moves) <= cap*n
        assert re.fullmatch('[a-f0-9]{64}', witness)
        return int(moves)

    def detail(tag, label):
        r = next(stream).split()
        assert r[0] == label and r[17] == raw[tag+'.pairs'] and r[20] == raw[tag+'.refined']
        tried, good, passed, undone = (int(r[i]) for i in (2, 10, 12, 14))
        assert 0 <= good <= tried <= passed + undone and passed >= good
        return tried, good, passed, undone

    first = 0
    deferred = iter(lines('checkpoint765.open'))
    rare = (BASE.parent/'lean/Fto/RareSlots.lean').read_text()
    ids = re.search(r'def rareSlots : List Slot := \[([0-9,\s]+)\]', rare)[1]
    ten = set(map(int, ids.split(',')[:15]))
    assert len(ten) == 15
    seen = set()
    for group in range(97):
        stop = {0: 2, 26: 33}.get(first, min(first+8, 766))
        name = f'{first}-{stop}'
        size = short = 0
        for i in range(first, stop):
            tag = f'r{i}'
            row = next(stream).split()
            n = min(N-WIDTH*i, WIDTH)
            assert row[:5] == [str(i),'start',str(i*WIDTH),'count',str(n)]
            assert row[14] == raw[tag+'.plans'] and row[16] == raw[tag+'.fast']
            direct, absent, pending = (int(row[j]) for j in (6, 8, 10))
            tried, good, passed, undone = detail(tag, str(i))
            assert n == direct+absent+pending == passed+undone
            assert tried <= pending and passed == direct+good
            route_count += route(tag, n, 20)
            size += n
            short += passed
            tally.update(short_direct=direct, short_refined=good)
        tag = 'a'+name
        route_count += route(tag, size-short, 32)
        _, good, passed, undone = detail(tag, name)
        assert passed+undone == size-short
        assert next(stream).split() == ['plans',raw[tag+'.plans'],'counts',raw[tag+'.fast']]
        residual = next(stream).split()
        end = cursor+int(residual[1])
        chunk = starts[cursor:end]
        assert end <= len(starts) and digest(b''.join(chunk)) == residual[3] == raw[tag+'.starts']
        assert residual[4:6] == ['misses','0'] and residual[8] == raw[tag+'.finish']
        cursor = end
        point = len({s.split()[0] for s in chunk})
        done = short+passed+point
        left = size-done
        assert 0 <= left <= undone
        assert next(stream) == (f'short {short} all direct {passed-good} all refined {good} '
                                f'pointwise {point} passed {done} open {left} total {size}')
        assert summary[group] == (f"{name} passed {done} {raw[tag+'.done']} "
                                  f"open {left} {raw[tag+'.left']}")
        ids = [next(deferred) for _ in range(left)]
        assert digest(''.join(v+'\n' for v in ids).encode()) == raw[tag+'.left']
        for v in map(int, ids):
            assert v in ten and v not in seen
            seen.add(v)
        tally.update(all_direct=passed-good, all_refined=good, pointwise=point, deferred=left)
        total += size
        first = stop
    assert first == 766 and total == N == sum(tally.values()) and cursor == len(starts)
    assert all(next(it, None) is None for it in (deferred, stream, entrances))
    assert summary[97].startswith(f'blocks 766 passed {N-len(seen)} open {len(seen)} passed sha256 ')
    assert summary[-1].endswith('combined 1155720372584474880 remaining 0 difficult 1155720372584474880')
    print('blocks', first, 'groups', group+1, 'routes', route_count, 'slots', total)
    print(' '.join(f'{k} {v}' for k,v in tally.items()))
    print('deferred', sorted(seen))
    print('exact original starts matched all group digests', cursor)

    print('repetitions', len(repeats), 'distinct', len(unique))
    starts = unique
    if (root/'CensusPoints.lean').exists():
        check_words.SRC = root
    packed = check_words.unpack('CensusPoints', with_word=True, folder='CensusPages')
    tsv = lines('points.tsv')
    lookup = dict(line.split('\t') for line in tsv)
    assert len(tsv) == len(lookup) == len(starts)
    lengths = Counter()
    for row in starts:
        _, raw_state = row.decode().split()
        solution = lookup.pop(raw_state)
        state, word, frame = record(raw_state+'\t'+solution)
        assert (state.to_bytes(60, 'little'), bytes(word), frame) == next(packed)
        lengths[len(word)] += 1
    assert next(packed, None) is None and not lookup
    print('Lean starts, frames and words matched', sum(lengths.values()), 'lengths', sorted(lengths.items()))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=BASE/'results/run32')
    assert __debug__
    parser.add_argument('--duplicates', type=Path, help='emit index pairs from uniform-runs and exit')
    args = parser.parse_args()
    if args.duplicates:
        duplicates(args.duplicates)
    else:
        check(args.root)
