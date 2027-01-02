"""Price all uniform two-turn routes by exact full-state symmetry orbit counts.

This minimizes the number of project orbits in the source obligations, without
assuming the corresponding full-state move bounds can actually be proved.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json
import math
import os
import struct
import sys
import time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, step, group_actions, parity
from global_checker_guard_slice_seeds import S
from global_checker_route import A, End

started = time.monotonic()
codes = struct.unpack("<369600I", (root / "center-codes.bin").read_bytes())
words = json.loads((root / "fiber-words-two.json").read_text())
raw = (root / "fiber-neighbors-two.bin").read_bytes()
nontrivial = set(json.loads((root / "fiber-two-stabilizers.json").read_text())["nontrivial_keys"])
incidence = defaultdict(set)
routes = {}
for i, (key, action) in enumerate(struct.iter_unpack("<QH", raw)):
    target, wi = divmod(i, len(words))
    incidence[key].add(target)
    route = len(words[wi]), wi, action
    if (key, target) not in routes or route < routes[key, target]:
        routes[key, target] = route
assert len(incidence) == 193686 and len(nontrivial) == 60
assert all(len(v) <= 2 for v in incidence.values())
assert all(len(incidence[k]) == 1 for k in nontrivial)


def cycles(p):
    assert sorted(p) == list(range(len(p)))
    seen, result = set(), []
    for i in range(len(p)):
        if i in seen:
            continue
        cycle, j = [], i
        while j not in seen:
            seen.add(j)
            cycle.append(j)
            j = p[j]
        result.append(cycle)
    return result


def even_conjugators(p, c):
    """Count even pi with pi p pi^-1 = c."""
    a, b = cycles(p), cycles(c)
    ca, cb = Counter(map(len, a)), Counter(map(len, b))
    if ca != cb:
        return 0
    z = math.prod((length ** n) * math.factorial(n) for length, n in ca.items())
    # An even-length cycle or a pair of equal-length cycles gives an odd
    # centralizer element. Otherwise every conjugator has the same parity.
    if any(length % 2 == 0 or n > 1 for length, n in ca.items()):
        return z // 2
    by_len = {len(cycle): cycle for cycle in b}
    pi = [0] * len(p)
    for cycle in a:
        for x, y in zip(cycle, by_len[len(cycle)]):
            pi[x] = y
    return z if parity(pi) == 0 else 0


assert even_conjugators(list(range(12)), list(range(12))) == math.factorial(12) // 2
assert solved[24:36] == bytes(range(24, 36))
corners = [step(solved, p)[:24] for p in End(A).core]
assert len(corners) == len(set(corners)) == 11520
group = group_actions()
colors = ((39, 40, 42, 43), (36, 37, 38, 41))
population = 239500800 * 11520
costs = {}
fixed_hist = Counter()
fixed_by_action = {}
for key in sorted(nontrivial):
    sites = {}
    for side, rank in enumerate((key >> 19, key & ((1 << 19) - 1))):
        sites.update({pos: colors[side][(codes[rank] >> (2*i)) & 3]
                      for i, pos in enumerate(S[side])})
    actions = [i for i, (p, c) in enumerate(group)
               if all(c[sites[p[j]]] == sites[j] for j in sites)]
    assert len(actions) == 2 and 0 in actions
    gi = next(i for i in actions if i != 0)
    if gi not in fixed_by_action:
        p, c = group[gi]
        assert all(p[p[j]] == j and c[c[j]] == j for j in range(60))
        pe = [p[j] - 24 for j in range(24, 36)]
        ce = [c[j] - 24 for j in range(24, 36)]
        inverse = [0] * 12
        for i, v in enumerate(pe):
            inverse[v] = i
        edges_fixed = even_conjugators(inverse, ce)
        corners_fixed = sum(all(c[x[p[j]]] == x[j] for j in range(24)) for x in corners)
        fixed_by_action[gi] = edges_fixed * corners_fixed
    fixed = fixed_by_action[gi]
    assert 0 <= fixed <= population and (population + fixed) % 2 == 0
    costs[key] = (population + fixed) // 2
    fixed_hist[fixed] += 1

with (root / "uniform-fiber-nontrivial-costs.tsv").open("w") as f:
    for key, cost in sorted(costs.items()):
        f.write(f"{key}\t{cost}\n")

# Every two-target source has trivial stabilizer and costs population.
# A one-target source costs its orbit count. An optimal edge cover can be
# reduced to a matching plus singletons, since replacing redundant edges by
# singletons never increases cost.
singleton = [population] * 864
single_key = [None] * 864
single_tail = [3] * 864
edge_key = {}
for key, targets in incidence.items():
    if len(targets) == 1:
        t = next(iter(targets))
        cost = costs.get(key, population)
        tail = routes[key, t][0]
        if single_key[t] is None or (cost, tail, key) < (singleton[t], single_tail[t], single_key[t]):
            singleton[t], single_tail[t], single_key[t] = cost, tail, key
    else:
        assert key not in nontrivial
        pair = tuple(sorted(targets))
        old = edge_key.get(pair)
        tail = max(routes[key, t][0] for t in pair)
        if old is None or (tail, key) < (max(routes[old, t][0] for t in pair), old):
            edge_key[pair] = key
edges = set(edge_key)
assert all(k is not None for k in single_key)
# First minimize full-state orbit obligations. Among equal-cost solutions,
# minimize the number of 21-turn obligations, then the number of 22-turn ones.
scale = 1_000_000
def penalty(tail):
    assert 0 <= tail <= 2
    return 865 if tail == 2 else int(tail == 1)
single_score = [c*scale + penalty(t) for c, t in zip(singleton, single_tail)]
edge_score = {pair: population*scale + penalty(max(routes[key, t][0] for t in pair))
              for pair, key in edge_key.items()}
adj = [set() for _ in singleton]
for a, b in edges:
    adj[a].add(b)
    adj[b].add(a)

seen = set()
components = []
for i in range(864):
    if i in seen:
        continue
    component = [i]
    seen.add(i)
    for v in component:
        for u in adj[v] - seen:
            seen.add(u)
            component.append(u)
    components.append(component)

states_examined = 0
chosen_pairs = []
def matching_saving(component):
    global states_examined
    index = {v: i for i, v in enumerate(component)}
    masks = [sum(1 << index[u] for u in adj[v]) for v in component]
    @lru_cache(None)
    def solve(mask):
        global states_examined
        states_examined += 1
        if states_examined > 2_000_000 or time.monotonic() - started > 120:
            raise RuntimeError("matching resource cap")
        if not mask:
            return 0
        vertices = [i for i in range(len(component)) if mask >> i & 1]
        v = min(vertices, key=lambda i: (masks[i] & mask).bit_count())
        rest = mask & ~(1 << v)
        best = solve(rest)
        neighbors = masks[v] & rest
        while neighbors:
            bit = neighbors & -neighbors
            u = bit.bit_length() - 1
            pair = tuple(sorted((component[v], component[u])))
            saving = single_score[component[v]] + single_score[component[u]] - edge_score[pair]
            best = max(best, saving + solve(rest ^ bit))
            neighbors -= bit
        return best
    mask = (1 << len(component)) - 1
    result = solve(mask)
    while mask:
        vertices = [i for i in range(len(component)) if mask >> i & 1]
        v = min(vertices, key=lambda i: (masks[i] & mask).bit_count())
        rest = mask & ~(1 << v)
        best = solve(mask)
        if solve(rest) == best:
            mask = rest
            continue
        neighbors = masks[v] & rest
        while neighbors:
            bit = neighbors & -neighbors
            u = bit.bit_length() - 1
            pair = tuple(sorted((component[v], component[u])))
            saving = single_score[component[v]] + single_score[component[u]] - edge_score[pair]
            if saving + solve(rest ^ bit) == best:
                chosen_pairs.append(tuple(sorted((component[v], component[u]))))
                mask = rest ^ bit
                break
            neighbors -= bit
        else:
            raise AssertionError("matching reconstruction")
    solve.cache_clear()
    return result


savings = sum(matching_saving(c) for c in components)
assignment = {}
for pair in chosen_pairs:
    for t in pair:
        assignment[t] = edge_key[pair]
for t in range(864):
    if t not in assignment:
        assert single_key[t] is not None
        assignment[t] = single_key[t]
selected = set(assignment.values())
actual_cost = sum(costs.get(key, population) for key in selected)
tails = {}
for t, key in assignment.items():
    tails[key] = max(tails.get(key, 0), routes[key, t][0])
actual_score = actual_cost*scale + sum(penalty(t) for t in tails.values())
assert actual_score == sum(single_score) - savings
orbit_budgets = Counter()
for key, tail in tails.items():
    orbit_budgets[23-tail] += costs.get(key, population)
assert sum(orbit_budgets.values()) == actual_cost
with (root / "uniform-fiber-weighted-routes.tsv").open("w") as f:
    for t, key in sorted(assignment.items()):
        length, wi, action = routes[key, t]
        f.write(f"{t}\t{key}\t{wi}\t{action}\t{23-length}\n")
out = dict(scope="Minimum number of full-state project orbits in source obligations "
                 "for fixed uniform tails of at most two moves. This ignores the "
                 "difficulty of the required 21- or 23-turn proofs.",
           population=population, source_keys=len(incidence), nontrivial_keys=len(nontrivial),
           nontrivial_singleton_targets=sum(c < population for c in singleton),
           fixed_full_state_histogram={str(k): v for k, v in sorted(fixed_hist.items())},
           graph_edges=len(edges), components=len(components), matching_states=states_examined,
           selected_source_fibers=len(selected), selected_pairs=len(chosen_pairs),
           source_budget_histogram=dict(Counter(23-t for t in tails.values())),
           orbit_obligations_by_budget=dict(sorted(orbit_budgets.items())),
           minimum_orbits=actual_cost, seconds=time.monotonic() - started)
(root / "uniform-fiber-weighted-price.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out), flush=True)
