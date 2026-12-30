"""Prepare and verify universal 60-site tail shortening targets.

Run from the repository root:
  python3 upper/universal_tail.py data/upper/universal_tail.dat first
  python3 upper/universal_tail.py data/upper/universal_tail.second.dat second

The stdout catalogue lists each representative and its rotational orbit.
"""
from argparse import ArgumentParser
from pathlib import Path

from audit_tails import tails, coordinate
from convert import rows
from key_pages import A
from tail_pages import subgroup

IDENTITY = bytes(range(60))
B = sorted(set(range(16)) - set(A))


def prod(a, b):
    return bytes(a[j] for j in b)


def inverse(a):
    return bytes(a.index(j) for j in IDENTITY)


def perm(word):
    p = IDENTITY
    for m in word:
        p = prod(p, rows[m])
    return p


def targets(second):
    ids, words = subgroup()
    out = {}
    for i, (p, e) in enumerate(tails):
        word = words[ids[p] * 81 + e]
        assert len(word) == 11
        assert coordinate(int("1" + "".join(format(m ^ 8, "x") for m in word[::-1]), 16)) == (p, e)
        for m in B if second else [None]:
            w = word + (bytes([m]) if m is not None else b'')
            out[i, m] = (w, perm(w))
    return out


def prep(target, kind):
    assert len(rows) == 28 and all(sorted(p) == list(IDENTITY) for p in rows)
    rotations = rows[16:]
    assert len(set(rotations)) == 12 and IDENTITY in rotations
    for r in rotations:
        assert all(prod(r, x) in rotations for x in rotations)
        assert all(prod(r, prod(m, inverse(r))) in rows[:16] for m in rows[:16])
    if kind == 'control':
        p = prod(perm([0, 3, 5, 14, 1, 10, 12, 7]), rotations[3])
        target.write_bytes(b''.join(rows) + p)
        print('Rotated eight-turn positive control')
        return
    second = kind == 'second'
    cases = targets(second)
    remaining = set(cases)
    lookup = {p: label for label, (_, p) in cases.items()}
    assert len(lookup) == (256 if second else 32)
    symmetries = [(r, inverse(r)) for r in rows[16:]]
    reps = []
    while remaining:
        label = min(remaining)
        w, p = cases[label]
        orbit = {lookup[t] for r, ir in symmetries
                 for t in [prod(r, prod(p, ir))] if t in lookup}
        reps.append((label, p, orbit))
        remaining -= orbit
    assert sum(len(orbit) for _, _, orbit in reps) == len(cases)
    Path(target).write_bytes(b''.join(rows) + b''.join(p for _, p, _ in reps))
    for i, (label, _, orbit) in enumerate(reps):
        print(i, label, sorted(orbit))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path)
    parser.add_argument('kind', choices=['first', 'second', 'control'])
    args = parser.parse_args()
    prep(args.target, args.kind)
