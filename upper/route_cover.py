"""Cover an explicit list of starts by shared ten-turn endpoints.

Use anchors --requests followed by --physical-routes. Group the resulting
positions with the native 60-site symmetry action. A numeric 12-byte tag
uniquely identifies each request to reverse.cpp. It is not a colour key.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from convert import apply, frames, move, move_maps, project, rows
from final_words import read
from join_data import action


def run(s, w):
    for m in w:
        s = bytes(move_maps[m](s))
    return s


def motions():
    # If t = symmetry(s), turn m on s corresponds to rename[m] on t.
    for r, k, keep, p, c in action():
        sites = bytes(p(bytes(range(60))))
        images = [apply(sites, row) for row in rows[:16]]
        rename = bytes(images.index(apply(row, sites)) for row in rows[:16])
        assert len(set(rename)) == 16
        yield int(not keep), p, c, rename


def prepare(path):
    group = list(motions())
    lookup, representative, ids, choices = {}, [], {}, defaultdict(dict)
    endpoints = 0
    with (path/'routes.tsv').open() as f:
        for line in f:
            raw, b, q, turns = line.rstrip().split('\t')
            side = int(b)
            word = bytes(map(move, turns.split()))
            assert side in (0, 1) and len(word) == 10
            y = run(project(list(map(int, raw))), word)
            if (side, y) not in lookup:
                s = min(bytes(p(y)).translate(c) for swap, p, c, _ in group if swap == side)
                i = len(representative)
                representative.append(s)
                for swap, p, c, rename in group:
                    t = bytes(p(s)).translate(c)
                    assert lookup.setdefault((swap, t), (i, rename))[0] == i
            i, rename = lookup[side, y]
            assert ids.setdefault(int(q), i) == i
            choices[i].setdefault(raw, (word, rename))
            endpoints += 1
    assert set(ids) == set(range((path/'queries.bin').stat().st_size // 8))
    by_start = defaultdict(set)
    for i, subset in choices.items():
        for raw in subset:
            by_start[raw].add(i)
    print('starts', len(by_start), 'routes', endpoints, 'queries', len(ids),
          'native representatives', len(representative))
    return representative, choices, by_start


def save(path, reps):
    with (path/'targets.txt').open('w') as f:
        for i, s in enumerate(reps):
            print('-', 0, 0, f'{i:024x}', 0, s.hex(), file=f)


def replay(path, reps, choices, by_start, files):
    words = {}
    for file in files:
        for (k, b, j), (word, frame) in read(file).items():
            i = int.from_bytes(b, 'big')
            assert k == j == 0 and len(word) <= 22 and i not in words
            assert run(reps[i], word) == frames[frame]
            words[i] = word
    # Remove starts once covered. Deterministic greedy cover with a
    # tie break on solution length, then the order of the representatives.
    left = set(by_start)
    bins, chosen, lengths = Counter(), [], Counter()
    available = {i: set(choices[i]) for i in words}
    with (path/'covers.tsv').open('w') as f:
        while available:
            i = min(available, key=lambda j: (-len(available[j]), len(words[j]), j))
            selected = available.pop(i)
            if not selected:
                break
            chosen.append(i)
            bins[len(selected)] += 1
            for raw in sorted(selected):
                left.remove(raw)
                for j in by_start[raw]:
                    if j in available:
                        available[j].remove(raw)
                prefix, rename = choices[i][raw]
                sol = prefix + bytes(rename[m] for m in words[i])
                t = run(project(list(map(int, raw))), sol)
                frame = frames.index(t)
                assert len(sol) <= 32
                lengths[len(sol)] += 1
                print(raw, i, sol.hex(), frame, sep='\t', file=f)
    (path/'left.txt').write_text(''.join(s+'\n' for s in sorted(left)))
    (path/'chosen.txt').write_text(''.join(f'{i}\n' for i in chosen))
    print('replayed finishes', len(words), 'greedy cover', len(chosen), 'unresolved', len(left))
    print('multiplicities', sorted(bins.items()), 'lengths', sorted(lengths.items()))
    print('full paths sha256', sha256((path/'covers.tsv').read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('words', type=Path, nargs='*')
    args = parser.parse_args()
    reps, choices, by_start = prepare(args.path)
    if args.words:
        replay(args.path, reps, choices, by_start, args.words)
    else:
        save(args.path, reps)
