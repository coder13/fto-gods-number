"""Check the cycle-count calculation against brute force on small groups."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import factorial, prod
from pathlib import Path
from random import Random
import json, subprocess, time

root = Path(__file__).resolve().parent
t = time.monotonic()
def inv(p):
    q = [0]*len(p)
    for i, v in enumerate(p):
        q[v] = i
    return tuple(q)
def compose(p, q):
    return tuple(p[v] for v in q)
def even(p):
    return sum(a > b for i, a in enumerate(p) for b in p[i+1:]) % 2 == 0
def cycles(p):
    unseen = set(range(len(p)))
    result = []
    while unseen:
        x = min(unseen)
        row = []
        while x in unseen:
            unseen.remove(x)
            row.append(x)
            x = p[x]
        result.append(row)
    return sorted(result, key=len)
def count(a, b):
    ca, cb = cycles(a), cycles(b)
    la, lb = list(map(len, ca)), list(map(len, cb))
    if la != lb:
        return 0
    multiplicity = Counter(la)
    z = prod(k**m * factorial(m) for k, m in multiplicity.items())
    if any(k % 2 == 0 or m > 1 for k, m in multiplicity.items()):
        return z//2
    q = [0]*len(a)
    for u, v in zip(cb, ca):
        for i, j in zip(u, v):
            q[i] = j
    return z if even(q) else 0

rng = Random(20270102)
brute_checks = 0
for n in range(4, 8):
    allp = list(permutations(range(n)))
    alle = [p for p in allp if even(p)]
    for _ in range(40):
        a, b = rng.choice(allp), rng.choice(allp)
        assert count(a, b) == sum(compose(a, x) == compose(x, b) for x in alle)
        # Include conjugate and split-class cases, which random pairs rarely hit.
        x = rng.choice(allp)
        b = compose(inv(x), compose(a, x))
        assert count(a, b) == sum(compose(a, y) == compose(y, b) for y in alle)
        brute_checks += 2

raw = (root/"transport-edge-maps.bin").read_bytes()
maps = [(tuple(raw[i:i+12]), tuple(raw[i+12:i+24])) for i in range(0, len(raw), 24)]
native = subprocess.check_output([str(root/"transport_collision"), str(root/"transport-edge-maps.bin"),
                                  "--check"], text=True)
lines = native.splitlines()
for line in lines:
    i, j, result = map(int, line.split())
    pi, ci = maps[i]
    pj, cj = maps[j]
    assert count(compose(inv(cj), ci), compose(pj, inv(pi))) == result

report = json.loads((root/"transport-collision.json").read_text())
n, m = report["even_edges"], report["maps"]
pair_mean = Fraction(report["sum_even_conjugators"], n)
assert pair_mean < m
envelopes = []
for sources in (51975, 100000, 250000, 1000000):
    upper = 1-(1-m/n)**sources
    # Concavity of 1-(1-d/n)^k and the pair-collision bound on mean d.
    lower = float(1-pair_mean/m)*upper
    envelopes.append(dict(sources=sources, expected_edge_fraction_lower=lower,
                          expected_edge_fraction_upper=upper))
out = dict(brute_small_group_checks=brute_checks, native_pair_checks=len(lines),
           mean_colliding_pairs_exact=str(pair_mean),
           mean_distinct_images_lower=float(m-pair_mean), mean_distinct_images_upper=m,
           random_source_envelopes=envelopes, seconds=time.monotonic()-t,
           scope="Uniform independent source edges with replacement, all edge maps allowed. "
                 "Optimistic edge reach only, ignoring center compatibility, move costs and full states.")
(root/"transport-collision-audit.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
