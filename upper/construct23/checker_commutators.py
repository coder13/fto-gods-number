"""Small physical control for B-centre-fixing commutators and conjugates."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lower/h200')]
from model import identity, solved, play, undo, frames
from extend23 import check

B = (3, 4, 6, 7)
MOVES = tuple(m for f in B for m in (f, f + 8))
SITES = tuple(36 + 3*f + j for f in B for j in range(3))


def zero_offset(w):
    return all(sum((1 if m < 8 else -1) for m in w if m % 8 == f) % 3 == 0 for f in B)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    short = {}
    for n in range(6):
        for w in product(MOVES, repeat=n):
            if zero_offset(w):
                a = play(identity, w)
                assert all(a[i] == i for i in SITES)
                short.setdefault(a, w)
    candidates = {}
    for a, b, c in product(MOVES, repeat=3):
        # c [a,b] c^-1, exactly the Lean conjugate of a commutator.
        w = (c, a, b, a ^ 8, b ^ 8, c ^ 8)
        p = play(identity, w)
        assert zero_offset(w) and all(p[i] == i for i in SITES)
        candidates.setdefault(p, w)
    new = {p: w for p, w in candidates.items() if p not in short}
    assert new and all(len(w) == 6 for w in new.values())
    assert all(p[24:36] == identity[24:36] for p in candidates)
    short_ec = {p[:36] for p in short}
    ec = {p[:36] for p in new} - short_ec
    # Remove exactly the edge and B-centre support, as in the physical
    # core/trit factorization. A shorter core spelling may have a nonzero
    # trit offset and therefore need not reach the same full permutation.
    support = set(range(24, 36)) | set(SITES)
    def core(p):
        return bytes(i if i in support else p[i] for i in identity)
    wanted = {core(p) for p in new}
    cheap_core = {}
    for n in range(6):
        for w in product(MOVES, repeat=n):
            p = play(identity, w)
            c = core(p)
            if c in wanted and c not in cheap_core:
                cheap_core[c] = (n, w, zero_offset(w))
    core_hist = Counter(cheap_core.get(core(p), (6, (), False))[0] for p in new)
    assert not any(z for _, _, z in cheap_core.values())
    projected_rows = []
    for p, w in sorted(new.items()):
        if core(p) not in cheap_core:
            continue
        n, shorter, _ = cheap_core[core(p)]
        q = play(identity, shorter)
        assert n == len(shorter) and core(q) == core(p) and q != p
        projected_rows.append(''.join(format(m, 'x') for m in w) + '\t' +
                              ''.join(format(m, 'x') for m in shorter) + '\t' + q.hex() + '\n')
    for p, w in list(new.items())[::max(1, len(new)//16)]:
        assert check(play(solved, w), undo(w)) in frames
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/'new.tsv').write_text(''.join(
        p.hex() + '\t' + ''.join(format(m, 'x') for m in w) + '\n' for p, w in sorted(new.items())))
    (args.output/'core-short.tsv').write_text(''.join(projected_rows))
    report = dict(short_full_actions=len(short), conjugate_candidates=len(MOVES)**3,
                  distinct_conjugate_actions=len(candidates), new_full_actions=len(new),
                  new_corner_edge_actions=len(ec),
                  new_exact_B_only_distance=6,
                  new_edge_and_B_centre_fixed=sum(p[24:36] == identity[24:36] and
                      all(p[i] == i for i in SITES) for p in new),
                  core_minimum_cost_histogram=dict(sorted(core_hist.items())),
                  shorter_core_with_nonzero_trit=len(cheap_core),
                  shortest_short_lengths=dict(sorted(Counter(map(len, short.values())).items())),
                  scope='Labelled 60-site permutations fixing B-centre sites. New means absent from B-only zero-offset words of length at most five. No comparison with other banks or global coverage.')
    (args.output/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
