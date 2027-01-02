"""Optimize uniform routing under hypothetical 21/22/23 proof costs.

Costs are relative per-orbit effort units, not measured wall times.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json
import struct
import sys
import time

root = Path(__file__).resolve().parent
started = time.monotonic()
words = json.loads((root / "fiber-words-two.json").read_text())
population = 239500800 * 11520
costs = dict(tuple(map(int, l.split())) for l in
             (root / "uniform-fiber-nontrivial-costs.tsv").read_text().splitlines())
remaining_mode = "--remaining" in sys.argv
credits = {}
if remaining_mode:
    for line in (root / "uniform-all-candidate-credits.tsv").read_text().splitlines():
        key, le21, le22, le23 = map(int, line.split())
        assert 0 <= le21 <= le22 <= le23 <= costs.get(key, population)
        credits[key] = (le23, le22, le21)
incidence = defaultdict(dict)
for i, (key, _) in enumerate(struct.iter_unpack("<QH", (root / "fiber-neighbors-two.bin").read_bytes())):
    t, wi = divmod(i, len(words))
    tail = len(words[wi])
    incidence[key][t] = min(incidence[key].get(t, 3), tail)
assert len(incidence) == 193686 and max(map(len, incidence.values())) == 2


def solve(prices):
    # A source costs its orbit count times the price of the strictest budget.
    def price(key, tail):
        return (costs.get(key, population) - credits.get(key, (0, 0, 0))[tail]) * prices[tail]
    def score(key, tail):
        penalty = 865 if tail == 2 else int(tail == 1)
        return price(key, tail)*1_000_000 + penalty
    singles = [None] * 864
    pairs = {}
    for key, targets in incidence.items():
        for t, tail in targets.items():
            candidate = score(key, tail), key
            if singles[t] is None or candidate < singles[t]:
                singles[t] = candidate
        if len(targets) == 2:
            pair = tuple(sorted(targets))
            candidate = score(key, max(targets.values())), key
            if pair not in pairs or candidate < pairs[pair]:
                pairs[pair] = candidate
    assert all(s is not None for s in singles)
    adj = [set() for _ in singles]
    for a, b in pairs:
        adj[a].add(b)
        adj[b].add(a)
    seen, components = set(), []
    for v in range(864):
        if v in seen:
            continue
        comp = [v]
        seen.add(v)
        for u in comp:
            for w in adj[u] - seen:
                seen.add(w)
                comp.append(w)
        components.append(comp)
    states = 0
    chosen = []
    for comp in components:
        index = {v: i for i, v in enumerate(comp)}
        masks = [sum(1 << index[u] for u in adj[v]) for v in comp]

        @lru_cache(None)
        def best(mask):
            nonlocal states
            states += 1
            if states > 2_000_000 or time.monotonic()-started > 120:
                raise RuntimeError("matching resource cap")
            if not mask:
                return 0
            v = min((i for i in range(len(comp)) if mask >> i & 1),
                    key=lambda i: (masks[i] & mask).bit_count())
            rest = mask & ~(1 << v)
            value = best(rest)
            for u in range(len(comp)):
                if not (masks[v] & rest) >> u & 1:
                    continue
                pair = tuple(sorted((comp[v], comp[u])))
                saving = singles[comp[v]][0] + singles[comp[u]][0] - pairs[pair][0]
                value = max(value, saving + best(rest & ~(1 << u)))
            return value

        mask = (1 << len(comp))-1
        best(mask)
        while mask:
            v = min((i for i in range(len(comp)) if mask >> i & 1),
                    key=lambda i: (masks[i] & mask).bit_count())
            rest = mask & ~(1 << v)
            value = best(mask)
            if best(rest) == value:
                mask = rest
                continue
            for u in range(len(comp)):
                if not (masks[v] & rest) >> u & 1:
                    continue
                pair = tuple(sorted((comp[v], comp[u])))
                saving = singles[comp[v]][0] + singles[comp[u]][0] - pairs[pair][0]
                if saving + best(rest & ~(1 << u)) == value:
                    chosen.append((pair, pairs[pair][1]))
                    mask = rest & ~(1 << u)
                    break
            else:
                raise AssertionError("matching reconstruction")
        best.cache_clear()
    assigned = {t: key for pair, key in chosen for t in pair}
    for t in range(864):
        if t not in assigned:
            assigned[t] = singles[t][1]
    tails = {}
    for t, key in assigned.items():
        tails[key] = max(tails.get(key, 0), incidence[key][t])
    actual_score = sum(score(key, tail) for key, tail in tails.items())
    actual = sum(price(key, tail) for key, tail in tails.items())
    expected = sum(s[0] for s in singles) - sum(
        singles[a][0] + singles[b][0] - pairs[a, b][0] for (a, b), _ in chosen)
    assert actual_score == expected
    orbits = Counter()
    remaining = Counter()
    for key, tail in tails.items():
        orbits[23-tail] += costs.get(key, population)
        remaining[23-tail] += costs.get(key, population) - credits.get(key, (0, 0, 0))[tail]
    if remaining_mode:
        routes = {}
        for i, (key, action) in enumerate(struct.iter_unpack("<QH", (root / "fiber-neighbors-two.bin").read_bytes())):
            t, wi = divmod(i, len(words))
            if assigned.get(t) != key:
                continue
            route = len(words[wi]), wi, action
            if t not in routes or route < routes[t]:
                routes[t] = route
        assert len(routes) == 864
        with (root / "uniform-fiber-remaining-routes.tsv").open("w") as f:
            for t, key in sorted(assigned.items()):
                tail, wi, action = routes[t]
                f.write(f"{t}\t{key}\t{wi}\t{action}\t{23-tail}\n")
    return dict(prices_by_tail=list(prices), effort_units=actual,
                effort_in_23_units=actual / prices[0],
                source_fibers=len(tails), orbits_by_budget=dict(sorted(orbits.items())),
                remaining_by_budget=dict(sorted(remaining.items())),
                matching_states=states)


scenarios = [(4, 4, 4), (4, 4, 5), (4, 4, 6), (4, 4, 7), (4, 4, 8), (4, 6, 10)]
if remaining_mode:
    scenarios = [(1, 1, 1)]
out = dict(scope="Exact minimum within uniform two-turn routing for assumed per-orbit "
                 "costs. Tuple order is budget 23, 22, 21. These prices are hypothetical "
                 "and do not measure proof generation or establish a runtime.",
           scenarios=[solve(p) for p in scenarios], seconds=time.monotonic()-started)
outname = "uniform-fiber-remaining-optimum.json" if remaining_mode else "uniform-fiber-budget-sensitivity.json"
(root / outname).write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out), flush=True)
