"""Shallow full-labelled check of the cheap-tail slide normal form."""
from collections import Counter
from pathlib import Path
import json

from global_checker_route import A, B
from global_checker_interleaved_fiber import mul
from model import identity, moves

ROOT = Path(__file__).resolve().parent


def bank(faces, other):
    letters = [moves[f + sign] for f in faces for sign in (0, 8)]
    dist = {identity: 0}
    layer = [identity]
    for d in range(1, 4):
        nxt = []
        for x in layer:
            for m in letters:
                y = mul(x, m)
                if y not in dist:
                    dist[y] = d
                    nxt.append(y)
        layer = nxt
    rows = [[] for _ in range(4)]
    for x, d in dist.items():
        if not d:
            continue
        r = sum(1 << i for i, f in enumerate(faces)
                if any(dist.get(mul(x, moves[f+s])) == d-1 for s in (0, 8)))
        c = sum(1 << i for i, f in enumerate(other)
                if mul(x, moves[f]) == mul(moves[f], x))
        rows[d].append((x, d, r, c))
    return rows


def main():
    banks = [bank(A, B), bank(B, A)]
    checked = 0
    for first in (0, 1):
        for k in (3, 4):
            for cap in (1, 2, 3):
                best = {}

                def visit(state, runs, cost):
                    nonlocal checked
                    if len(runs) == k:
                        ds = tuple(x[1] for x in runs)
                        valid = True
                        for i in range(k-2):
                            _, d, r, _ = runs[i]
                            _, _, _, c = runs[i+1]
                            _, e, _, _ = runs[i+2]
                            z = r & c if d >= 2 else 0
                            if i+2 == k-1:
                                slide = z and e < cap and (e >= 2 or z & ~runs[i+2][2])
                            else:
                                slide = z and e >= 2
                            if slide:
                                valid = False
                        rank = (cost, ds)
                        if state not in best or rank < best[state][0]:
                            best[state] = (rank, bool(valid))
                        elif rank == best[state][0] and valid:
                            best[state] = (rank, True)
                        checked += 1
                        return
                    side = (first+len(runs)) % 2
                    remaining = k-len(runs)-1
                    for d in range(1, min(3, 5-cost-remaining)+1):
                        if not remaining and d > cap:
                            continue
                        for row in banks[side][d]:
                            visit(mul(state, row[0]), runs+[row], cost+d)

                visit(identity, [], 0)
                assert all(valid for _, valid in best.values()), (first, k, cap)
    result = dict(total_tuples_checked=checked, max_total_price=5, runs=[3, 4],
                  tail_caps=[1, 2, 3], scope='Full labelled shallow control of existence '
                  'of a minimum-cost, lexicographically minimal slide-safe representative.')
    (ROOT / 'results/global-checker-cheap-tail-audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result)


if __name__ == '__main__':
    main()
