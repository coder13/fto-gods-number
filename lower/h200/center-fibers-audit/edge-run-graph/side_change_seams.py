"""Count exact cheap two-board actions for a bounded side-change cut."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from model import identity, moves
from priced_corner_gate import board_prices

BOARDS = ((0, 1, 2, 5), (3, 4, 6, 7))
PAD = bytes(range(60, 256))


def mul(a, b):
    return b.translate(a + PAD)


def closure(gens, depth=None):
    dist = {identity: 0}
    queue = [identity]
    for p in queue:
        d = dist[p]
        if depth is not None and d == depth:
            continue
        for g in gens:
            q = mul(p, g)
            if q not in dist:
                dist[q] = d + 1
                queue.append(q)
    return dist


def factor_superset(board):
    # Restrict to disjoint invariant sets of sites. The product of their
    # generated groups contains every physical board action.
    ts = set(range(24, 36)) | {36 + 3*f + j for f in board for j in range(3)}
    cs = set(range(60)) - ts
    gens = [moves[f + k] for k in (0, 8) for f in board]
    def restrict(p, sites):
        return bytes(p[i] if i in sites else i for i in range(60))
    assert all({p[i] for i in ts} == ts and {p[i] for i in cs} == cs for p in gens)
    core = closure([restrict(p, cs) for p in gens])
    trit = closure([restrict(p, ts) for p in gens])
    assert len(core) == 11520 and len(trit) == 81
    assert all(mul(restrict(p, cs), restrict(p, ts)) == p for p in gens)
    return list(core), list(trit)


def main():
    assert __debug__
    factors = [factor_superset(b) for b in BOARDS]
    a, t = factors[0]
    superset = {mul(c, h) for c in a for h in t}
    assert len(superset) == 933120
    b, u = factors[1]
    intersection = sum(mul(c, h) in superset for c in b for h in u)
    assert intersection == 1
    del superset
    small = [closure([moves[f + k] for k in (0, 8) for f in board], 4)
             for board in BOARDS]
    assert all(Counter(d.values()) == {0: 1, 1: 8, 2: 48, 3: 288, 4: 1728}
               for d in small)
    banks = []
    for side in range(2):
        bank = {}
        for a, da in small[side].items():
            if not da:
                continue
            for b, db in small[1-side].items():
                if not db or da + db > 5:
                    continue
                p = mul(a, b)
                assert p not in bank
                bank[p] = da + db
        banks.append(bank)
    overlap = banks[0].keys() & banks[1].keys()
    commuting = {mul(moves[a+u], moves[b+v])
                 for a in BOARDS[0] for b in BOARDS[1]
                 for u in (0, 8) for v in (0, 8)
                 if mul(moves[a+u], moves[b+v]) == mul(moves[b+v], moves[a+u])}
    assert len(commuting) == 16 and commuting == overlap
    union = banks[0].keys() | banks[1].keys()
    hist = Counter(min(bank.get(p, 99) for bank in banks) for p in union)
    assert all(banks[0][p] == banks[1][p] for p in overlap)
    # Factorized counts only. Four-run actions can collide, so these are
    # representation counts, not distinct full-site permutations.
    prices = []
    for board in BOARDS:
        hist_by_trit, _ = board_prices(board)
        h = Counter({d: sum(row[d] for row in hist_by_trit) for d in range(24)})
        prices.append({d: n for d, n in h.items() if d and n})
    assert prices[0] == prices[1]
    h = prices[0]
    pair = Counter()
    for a, x in h.items():
        for b, y in h.items():
            pair[a+b] += x*y
    assert sum(n for d, n in pair.items() if d <= 5) == len(banks[0])
    four = Counter()
    staged = Counter()
    for a, x in pair.items():
        for b, y in pair.items():
            if a+b <= 11:
                four[a+b] += x*y
                if a >= 6 and b <= 5:
                    staged[a+b] += x*y
    print(json.dumps(dict(
        scope='Physical two-run actions, both starting boards, nonidentity runs, additive board cost <=5.',
        board_group_superset_sizes=[933120, 933120],
        intersection_size=intersection,
        four_run_endpoint_counts_per_orientation=dict(
            all_four_run_tuples_at_most_11=sum(four.values()),
            staged_four_run_tuples_at_most_11=sum(staged.values()),
            staged_by_cost=dict(sorted(staged.items())),
            caveat='Tuple counts only; distinct four-run actions may collide.',
        ),
        board_ball_histograms=[dict(sorted(Counter(d.values()).items())) for d in small],
        orientation_sizes=list(map(len, banks)),
        cross_orientation_overlap=len(overlap),
        overlap_is_exactly_commuting_single_turn_pairs=True,
        distinct_actions=len(union),
        minimum_two_run_cost_histogram=dict(sorted(hist.items())),
        cut_rule='For a shortest solution with >=8 runs and <=23 turns, the first four or last four runs cost <=11. Orient from that endpoint. If its first pair costs <=5, cut there; otherwise its first pair costs >=6 and its second pair costs <=5, with total <=11.'
    ), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
