"""Bound the short three-run bank forced by a long alternating word."""
from collections import Counter
from itertools import product
import json
from side_change_seams import BOARDS, closure, factor_superset, identity, moves, mul
from priced_corner_gate import board_prices
from model import group_actions


def inv(p):
    q = bytearray(len(p))
    for i, j in enumerate(p):
        q[j] = i
    return bytes(q)


def conjugate(p, x):
    return mul(inv(p), mul(x, p))


def minimum_avoiding(n):
    # Lengths at least 6 can be capped at 6 without affecting the predicate.
    dp = {(0, 0): 0}
    for i in range(n):
        out = {}
        for (a, b), cost in dp.items():
            for c in range(1, 7):
                if i >= 2 and b == 1 and a + c <= 5:
                    continue
                key = b, c
                out[key] = min(out.get(key, 10**9), cost + c)
        dp = out
    return min(dp.values())


def main():
    assert __debug__
    minima = {n: minimum_avoiding(n) for n in (12, 13)}
    assert minima == {12: 22, 13: 24}
    # Independent direct enumeration of short sequences checks the recurrence.
    for n in range(3, 7):
        brute = min(sum(w) for w in product(range(1, 7), repeat=n)
                    if not any(w[i] == 1 and w[i-1] + w[i+1] <= 5
                               for i in range(1, n-1)))
        assert brute == minimum_avoiding(n)

    # Verify the physical board-group size using the audited factor model.
    for board in BOARDS:
        hist, _ = board_prices(board)
        assert sum(map(sum, hist)) == 933120
    core, trit = factor_superset(BOARDS[0])
    group = {mul(c, t) for c in core for t in trit}
    assert len(group) == 933120
    b = moves[BOARDS[1][0]]
    bi = inv(b)
    intersection = sum(mul(bi, mul(a, b)) in group for a in group)
    assert intersection == 108
    # Side-preserving symmetries act transitively on the eight turns of B.
    images = set()
    side_symmetries = 0
    move_ids = {m: i for i, m in enumerate(moves)}
    for p, _ in group_actions():
        rename = [move_ids[conjugate(p, m)] for m in moves]
        if {rename[f] % 8 for f in BOARDS[0]} == set(BOARDS[0]):
            side_symmetries += 1
            images.add(rename[BOARDS[1][0]])
    assert side_symmetries == 288
    assert images == {f+k for f in BOARDS[1] for k in (0, 8)}
    del group

    small = [closure([moves[f+k] for k in (0, 8) for f in board], 4)
             for board in BOARDS]
    assert all(Counter(d.values()) == {0: 1, 1: 8, 2: 48, 3: 288, 4: 1728}
               for d in small)
    banks, rows = [], []
    for side in range(2):
        bank = {}
        for a, da in small[side].items():
            if not da:
                continue
            for f in BOARDS[1-side]:
                for k in (0, 8):
                    ab = mul(a, moves[f+k])
                    for c, dc in small[side].items():
                        if not dc or da + dc > 5:
                            continue
                        p, cost = mul(ab, c), da + 1 + dc
                        old, n = bank.get(p, (99, 0))
                        bank[p] = min(old, cost), n + 1
        banks.append(bank)
        rows.append(dict(raw=sum(n for _, n in bank.values()), distinct=len(bank),
                         minimum_cost_hist=dict(sorted(Counter(d for d, _ in bank.values()).items())),
                         multiplicity_hist=dict(sorted(Counter(n for _, n in bank.values()).items()))))
    overlap = banks[0].keys() & banks[1].keys()
    all_actions = banks[0].keys() | banks[1].keys()
    triple_cost = {p: min(bank.get(p, (99, 0))[0] for bank in banks) for p in all_actions}
    # A shortest word with the fewest runs cannot contain a triple that
    # can be replaced by <=2 runs at no greater physical cost.
    six = [closure([moves[f+k] for k in (0, 8) for f in board], 6)
           for board in BOARDS]
    reduced = {}
    for side in range(2):
        for p, cost in six[side].items():
            reduced[p] = min(reduced.get(p, 99), cost)
        left = [(p, d) for p, d in six[side].items() if 0 < d < 6]
        right = [(p, d) for p, d in six[1-side].items() if 0 < d < 6]
        for a, da in left:
            for b, db in right:
                if da + db <= 6:
                    p, cost = mul(a, b), da + db
                    if cost < reduced.get(p, 99):
                        reduced[p] = cost
    irreducible = {p: d for p, d in triple_cost.items() if reduced.get(p, 99) > d}
    print(json.dumps(dict(scope='Three runs, middle turn costs one, outer board costs sum to at most five.',
        minimum_turns_avoiding_short_triple=minima, singleton_intersection=intersection,
        unrestricted_triple_actions_per_fixed_middle=933120**2//intersection,
        orientation_rows=rows, cross_orientation_overlap=len(overlap),
        distinct_union=len(all_actions),
        irreducible_union=len(irreducible),
        irreducible_minimum_cost_hist=dict(sorted(Counter(irreducible.values()).items())),
        reducible_union=len(all_actions)-len(irreducible),
        cut_rule='Any <=23-turn word with >=13 nonempty runs contains a triple with middle cost 1 and outer costs summing to <=5.'),
        indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
