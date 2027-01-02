"""Capacity obstruction for a corner + one-palette checkpoint.

Read the output of global_checker_corner_palette.py --samples 0 --returns.
The optional shallow enumeration checks the walk recurrence independently.
"""
import argparse
from hashlib import sha256
from functools import lru_cache
import json
from math import comb, factorial
from pathlib import Path

from family_wave_mixed_incidence_verify import AS
from model import allow, frames, identity, moves, require, step

RULES = Path(__file__).resolve().parent / "results/checkpoint-capacity-v1/rules-depth6.txt"
RULES_SHA256 = "79ed581a69e68abc3595b6cde9502b5affc3dbf7841a4d0723868c2fefbf7899"


@lru_cache(maxsize=None)
def shortlex_prefix_counts(limit):
    """Count irreducible prefixes after verified, action-preserving rewrites."""
    from global_checker_shortlex import verify, normal
    raw = RULES.read_bytes()
    require(sha256(raw).hexdigest() == RULES_SHA256, "shortlex corpus digest")
    pairs = [line.split() for line in raw.decode().splitlines()]
    rules = dict(pairs)
    require(len(rules) == len(pairs) == 24540, "shortlex corpus size")
    verify(rules)
    lengths = sorted({len(w) for w in rules})
    require(lengths == [5, 6], "shortlex rule lengths")
    alphabet = "0123456789abcdef"
    prefixes = {""} | set(alphabet)
    for w in rules:
        prefixes.update(w[:i] for i in range(1, len(w)))
    transitions = {}
    for p in prefixes:
        row = []
        for c in alphabet:
            q = p + c
            if ((p and not normal(p[-1] + c)) or
                    any(q[-n:] in rules for n in lengths if len(q) >= n)):
                continue
            while q not in prefixes:
                q = q[1:]
            row.append(q)
        transitions[p] = row
    mass = {"": 1}
    counts = [1]
    for _ in range(limit):
        nxt = {}
        for p, n in mass.items():
            for q in transitions[p]:
                nxt[q] = nxt.get(q, 0) + n
        mass = nxt
        counts.append(counts[-1] + sum(mass.values()))
    require(all(a <= b for a, b in zip(counts, trace_prefix_counts(limit))),
            "shortlex language inclusion")
    return counts


def trace_prefix_counts(limit):
    """Upper bound on distinct actions using local trace-normal spellings."""
    # A shortest, then lexicographically least (face-first), spelling has
    # neither adjacent same-face turns nor inverted commuting faces.
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            if i % 8 == j % 8:
                require(step(a, b) == identity or step(a, b) in moves, "same-face reduction")
            if not allow[16*i+j] and i % 8 != j % 8:
                require(step(a, b) == step(b, a), "commutation")
    counts = [1] * (limit + 1)
    endings = [1] * 16
    for d in range(1, limit + 1):
        counts[d] = counts[d-1] + sum(endings)
        endings = [sum(endings[i] for i in range(16) if allow[16*i+j])
                   for j in range(16)]
    blocks = [1]
    exact = [1]
    for d in range(1, limit + 1):
        exact.append(sum(16 * 12**(b-1) * comb(b, d-b)
                         for b in range((d+1)//2, d+1)))
        blocks.append(blocks[-1] + exact[-1])
    # Evaluate the operator-series recurrence at A=C=16. Its coefficients
    # must equal the independent count of formal opposite-pair blocks.
    dc = (1, 2, -3, -4, 4)
    for d in range(1, limit + 1):
        f = lambda lag: exact[d-lag] if d >= lag else 0
        value = ((dc[d] if d < len(dc) else 0) + 14*f(1)
                 + (16-16-13)*f(2) - 12*f(3) + 12*f(4))
        require(value == exact[d], "block-series scalar recurrence")
    require(counts == blocks, "independent block-language count")
    return counts


def shallow_returns(depth):
    sites = tuple(range(24)) + tuple(AS)
    index = {site: i for i, site in enumerate(sites)}
    actions = [tuple(index[m[i]] for i in sites) for m in moves]
    goals = {bytes(f[i] for i in sites) for f in frames}
    high = [0] * (depth + 1)
    for goal in goals:
        counts = [0] * (depth + 1)

        def visit(state, last_face, d):
            counts[d] += state in goals
            if d < depth:
                for m, action in enumerate(actions):
                    if m % 8 != last_face:
                        visit(bytes(state[i] for i in action), m % 8, d + 1)

        visit(goal, -1, 0)
        high = list(map(max, high, counts))
    return high


def shallow_trace_returns(depth):
    opposite = (7, 6, 3, 2, 5, 4, 1, 0)
    blocks = []
    for i, j in enumerate(opposite):
        if i < j:
            blocks.extend((i, 1, moves[x]) for x in (i, i+8, j, j+8))
            blocks.extend((i, 2, step(moves[x], moves[y]))
                          for x in (i, i+8) for y in (j, j+8))
    sites = tuple(range(24)) + tuple(AS)
    index = {site: i for i, site in enumerate(sites)}
    actions = [(axis, cost, tuple(index[m[i]] for i in sites)) for axis, cost, m in blocks]
    goals = {bytes(f[i] for i in sites) for f in frames}
    high = [0] * (depth + 1)
    for goal in goals:
        counts = [0] * (depth + 1)

        def visit(state, last_axis, d):
            counts[d] += state in goals
            for axis, cost, action in actions:
                if axis != last_axis and d + cost <= depth:
                    visit(bytes(state[i] for i in action), axis, d + cost)

        visit(goal, -1, 0)
        high = list(map(max, high, counts))
    return high


def shallow_profile(depth, trace=False):
    sites = tuple(range(24)) + tuple(AS)
    index = {site: i for i, site in enumerate(sites)}
    actions = [tuple(index[m[i]] for i in sites) for m in moves]
    goals = [bytes(f[i] for i in sites) for f in frames]
    counts = [[0] * 13 for _ in range(depth + 1)]
    if trace:
        opposite = (7, 6, 3, 2, 5, 4, 1, 0)
        blocks = []
        for i, j in enumerate(opposite):
            if i < j:
                blocks.extend((i, 1, actions[x]) for x in (i, i+8, j, j+8))
                blocks.extend((i, 2, tuple(actions[x][k] for k in actions[y]))
                              for x in (i, i+8) for y in (j, j+8))

    def visit(state, last_face, d):
        score = max((sum(a == b for a, b in zip(state[24:], g[24:]))
                     for g in goals if state[:24] == g[:24]), default=-1)
        if score >= 0:
            counts[d][score] += 1
        if trace:
            for axis, cost, action in blocks:
                if axis != last_face and d + cost <= depth:
                    visit(bytes(state[i] for i in action), axis, d + cost)
        elif d < depth:
            for m, action in enumerate(actions):
                if m % 8 != last_face:
                    visit(bytes(state[i] for i in action), m % 8, d + 1)

    visit(goals[0], -1, 0)
    return counts


def report(data, check=False, trace=False, shortlex=False):
    trace_profile = "trace_relaxed_return_scores" in data
    profile = data.get("trace_relaxed_return_scores" if trace_profile else "relaxed_return_scores")
    if profile is not None:
        require(len(profile) == (20 if trace_profile else 13)
                and all(len(row) == 13 for row in profile), "profile size")
        if check:
            require(shallow_profile(4, trace_profile) == profile[:5], "direct shallow profile check")
        return {
            "scope": "Corner-exact checkpoint with at least q matching sites of one palette.",
            "thresholds": [
                report({("trace_normal_return_walks_max" if trace_profile else "face_normal_return_walks_max"):
                        [sum(row[q:]) for row in profile]}, trace=trace or trace_profile,
                       shortlex=shortlex)
                | {"matching_sites": q}
                for q in range(13)
            ]
        }
    trace_tail = "trace_normal_return_walks_max" in data
    walks = data["trace_normal_return_walks_max" if trace_tail else "face_normal_return_walks_max"]
    require(len(walks) in (13, 17, 20, 24) and walks[0] == 1, "return counts")
    if check:
        depth = 6 if trace_tail else 4
        direct = shallow_trace_returns(depth) if trace_tail else shallow_returns(depth)
        require(direct == walks[:depth + 1], "direct shallow walk check")
    # Full fixed-frame legal-state census, before quotienting rotations.
    population = 11520 * (factorial(12) // 2) * 369600**2
    prefixes = (shortlex_prefix_counts(23) if shortlex else trace_prefix_counts(23) if trace else
                [1 + 16 * (14**k - 1) // 13 for k in range(24)])
    rows = []
    for prefix in range(24 - len(walks), 24):
        tail = 23 - prefix
        prefix_count = prefixes[prefix]
        cap = len(frames) * sum(walks[:tail + 1]) * prefix_count
        rows.append(dict(prefix_limit=prefix, tail_limit=tail,
                         prefix_spellings=prefix_count,
                         goal_return_walks=sum(walks[:tail + 1]),
                         capacity_upper_bound=cap,
                         percent_upper_bound=100 * cap / population))
    windows = []
    partition_windows = []
    for k in range(12, min(19, len(walks)-1) + 1):
        cap = 24 * sum((prefixes[p] - (prefixes[p-1] if p else 0))
                       * sum(walks[:min(k, 23-p) + 1])
                       for p in range(k + 1))
        partition_windows.append(dict(phase_limit=k, capacity_upper_bound=cap,
                                      percent_upper_bound=100 * cap / population))
    if len(walks) in (20, 24):
        for lo, hi in ((3, 20), (4, 19), (5, 18), (6, 17), (7, 16), (8, 15),
                       (9, 14), (10, 13), (11, 12)):
            if lo < rows[0]["prefix_limit"]:
                continue
            cap = 2 * sum(r["capacity_upper_bound"] for r in rows
                          if lo <= r["prefix_limit"] <= hi)
            windows.append(dict(prefix_min=lo, prefix_max=hi,
                                either_side_capacity_upper_bound=cap,
                                percent_upper_bound=100 * cap / population))
    return dict(population=population, prefix_language=("verified shortlex rules and ordered commuting faces"
                if shortlex else "same-face reduction and ordered commuting faces"
                if trace else "same-face reduction"),
                tail_grammar=("opposite-face block normal form" if trace_tail else "same-face reduction"),
                **{("trace_normal_return_walks_max" if trace_tail else "face_normal_return_walks_max"): walks},
                rows=rows, windows=windows, partition_windows=partition_windows,
                scope="Fixed corner plus one named centre-palette checkpoint; "
                "prefix <= k and tail <= 23-k. Counts are upper bounds with "
                "multiplicity. Full legal-state census and projected action are native "
                "computations; no Lean proof of this numerical bound.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--check-shallow", action="store_true")
    parser.add_argument("--trace-prefix", action="store_true", help="also normalize commuting prefix turns")
    parser.add_argument("--shortlex-prefix", action="store_true", help="use the verified depth-six rewrite corpus")
    parser.add_argument("--partition-summary", action="store_true", help="show only disjoint-prefix bounds")
    args = parser.parse_args()
    result = report(json.loads(args.input.read_text()), args.check_shallow,
                    args.trace_prefix or args.shortlex_prefix, args.shortlex_prefix)
    if args.partition_summary:
        if "thresholds" in result:
            result = dict(scope=result["scope"], thresholds=[
                dict(matching_sites=t["matching_sites"], population=t["population"],
                     partition_windows=t["partition_windows"]) for t in result["thresholds"]])
        else:
            result = {k: result[k] for k in ("population", "prefix_language", "tail_grammar",
                                             "partition_windows", "scope")}
    print(json.dumps(result, indent=2))
