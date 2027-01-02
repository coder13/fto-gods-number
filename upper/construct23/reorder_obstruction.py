"""Native audit of the selected B-core/suffix reorder. No search or GPU."""
from pathlib import Path
from itertools import combinations
import json
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import identity, moves, solved, step, play, undo

B = (3, 4, 6, 7)
SUFFIXES = ('138424d', 'ac1f5f2', '06ab0ed', '17df865')


def main():
    start = monotonic()
    # Native moves are pull permutations. Commutators have zero edge trit.
    gens = []
    for a, b in combinations(B, 2):
        for x, y in ((a, b), (a, b ^ 8), (a ^ 8, b), (a ^ 8, b ^ 8)):
            w = (x, y, x ^ 8, y ^ 8)
            p = play(identity, w)
            if p not in gens:
                gens.append(p)
    for p in gens:
        assert p[24:36] == identity[24:36]
    # Closure in labelled site permutations. Bound prevents accidental growth.
    group = [identity]
    seen = {identity}
    for p in group:
        for g in gens:
            q = step(p, g)
            if q not in seen:
                seen.add(q)
                group.append(q)
                if len(group) > 11520:
                    raise ValueError('zero-trit closure exceeds expected bound')
    assert len(group) == 11520
    assert all(p[24:36] == identity[24:36] for p in group)
    # The checked Shell/Algebra representation gives at most 11520 labelled
    # B actions at fixed trit. This closure therefore exhausts them.
    loop = (4, 3, 12, 11)
    assert play(identity, loop) in seen
    rows = []
    for text in SUFFIXES:
        suffix = tuple(int(c, 16) for c in text)
        seed = play(solved, suffix)
        before = {play(step(solved, p), suffix) for p in group}
        after = {step(seed, p) for p in group}
        assert len(before) == len(after) == 11520
        target = play(solved, loop + suffix)
        rows.append(dict(suffix=text, before=len(before), after=len(after),
                         intersection=len(before & after),
                         outside_after=len(before - after),
                         loop_target_in_after=target in after))
    print(json.dumps(dict(generators=len(gens), group=len(group), rows=rows,
                          seconds=round(monotonic()-start, 3),
                          scope='Fixed suffix followed by zero-trit B only; '
                                'not arbitrary low-head routes.'), indent=2))


if __name__ == '__main__':
    main()
