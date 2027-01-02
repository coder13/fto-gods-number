"""Count additional fixed-frame states from two independent boundary fusions.

No search: reuse the existing correction, middle and depth-three arrival banks.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lower/h200')]
from model import identity, solved, play, undo, frames
from extend23 import check


def fuse(a, b):
    if a == b:
        return [a ^ 8]
    if a ^ 8 == b:
        return []
    return [a, b]


def save(a, b):
    return 2 - len(fuse(a, b))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    start = time.monotonic()
    raw = (HERE / 'MultiBody.lean').read_bytes()
    src = raw.decode()

    def words(name):
        i = re.search(r'def ' + name + r' : List \(List Move\) :=\s*', src).end()
        return json.JSONDecoder().raw_decode(src[i:])[0]

    atoms = [[]] + words('atomWords')
    pairs = re.search(r'def correctionPairs : List \(Fin 17 × Fin 17\) :=\s*\[(.*?)\]', src, re.S).group(1)
    bank = [atoms[int(i)] + atoms[int(j)] for i, j in re.findall(r'\((\d+),(\d+)\)', pairs)] + words('extraWords')
    middle = words('middleWords')
    tails = words('allTailWords')
    short = words('shortWords')
    bank_states = {play(solved, w) for w in bank}
    assert len(bank_states) == len(bank) == 423
    assert all(s[24:] == solved[24:] for s in bank_states)
    assert {play(solved, w) for w in short} <= bank_states
    assert {tuple(w) for w in short} == {tuple(w) for w in bank if len(w) <= 16}
    assert all(play(solved, w)[24:36] == solved[24:36] for w in middle)
    assert len({play(solved, w)[24:] for w in middle}) == len(middle) == 97
    assert len({play(solved, w)[24:36] for w in tails}) == len(tails) == 1585
    assert all(len(w) == 4 for w in middle if w)
    long = [w for w in bank if len(w) == 18]
    assert len(long) == 262
    # A boundary fusion never changes the full labelled-site permutation.
    for a in range(16):
        for b in range(16):
            assert play(solved, [a, b]) == play(solved, fuse(a, b))
            assert play(identity, [a, b]) == play(identity, fuse(a, b))

    kh = Counter(w[-1] for w in long)
    vh = Counter((w[0], w[-1]) for w in middle if w)
    result = {}
    witnesses = []
    for depth in (2, 3):
        selected = [w for w in tails if len(w) == depth]
        uh = Counter(w[0] for w in selected)
        by_saving = Counter()
        for a, na in kh.items():
            for (b, c), nb in vh.items():
                for d, nd in uh.items():
                    by_saving[save(a, b) + save(c, d)] += na * nb * nd
        required = 18 + 4 + depth - 23
        accepted = sum(n for savings, n in by_saving.items() if savings >= required)
        result[str(depth)] = dict(tails=len(selected), required_saving=required,
                                  savings_histogram=dict(sorted(by_saving.items())),
                                  additional_fixed_frame_states=accepted)
        # Replay representative accepted words through both boundaries.
        for k in long[::31]:
            for v in [w for w in middle if w][::13]:
                for u in selected[::max(1, len(selected)//9)]:
                    reduced = k[:-1] + fuse(k[-1], v[0]) + v[1:-1] + fuse(v[-1], u[0]) + u[1:]
                    assert play(solved, reduced) == play(solved, k + v + u)
                    if len(reduced) <= 23:
                        assert play(play(solved, k + v + u), undo(reduced)) == solved
                        if not any(w['depth'] == depth for w in witnesses):
                            target = play(solved, k + v + u)
                            assert check(target, undo(reduced)) in frames
                            witnesses.append(dict(depth=depth, correction=k, middle=v,
                                                  arrival=u, reduced=reduced))
        assert any(w['depth'] == depth for w in witnesses)
    report = dict(source_sha256=hashlib.sha256(raw).hexdigest(), long_corrections=len(long),
                  nonempty_middles=sum(bool(v) for v in middle), by_depth=result,
                  geometric_witnesses=witnesses,
                  additional_fixed_frame_states=sum(r['additional_fixed_frame_states'] for r in result.values()),
                  seconds=round(time.monotonic()-start, 3),
                  scope='Exact count for the two independent same-face boundary fusions, relative to the earlier wide, depth-three and reordered banks. Distinct tail edges, middle bodies and correction endpoints separate the states. Other inventories and symmetry not reconciled.')
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
