"""Burnside size and continuation bounds for the corner+edge projection."""
from collections import Counter
import argparse
import json
from math import factorial
from pathlib import Path

from global_checker_inverse_capacity import fixed_even_edges
from model import allow, corner_tree, group_actions, moves, require


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ball", type=Path)
    a = p.parse_args()
    report = json.loads(a.ball.read_text())
    rows = report["rows"]
    d = rows[-1]["depth"]
    require(d in (7, 8) and len(rows) == d+1, "complete depth 7 or 8")
    corners = list(corner_tree())
    fixed = Counter()
    for p,c in group_actions():
        ep = tuple(i-24 for i in p[24:36])
        ec = tuple(i-24 for i in c[24:36])
        ne = fixed_even_edges(ep, ec)
        nc = sum(bytes(c[x[p[i]]] for i in range(24)) == x for x in corners)
        fixed[ne*nc] += 1
    total = sum(k*v for k,v in fixed.items())
    require(total % 576 == 0, "Burnside divisibility")
    orbit_count = total//576
    # Any shortest path has no consecutive turns on the same face and
    # satisfies the commuting-face order. Count admissible suffix spellings.
    suffix = [1]*16
    sums = [1]*16
    for _ in range(10-d):
        suffix = [sum(suffix[n] for n in range(16) if allow[16*m+n])
                  for m in range(16)]
        sums = [a+b for a,b in zip(sums,suffix)]
    factor = max(sums)
    n = 11520 * (factorial(12)//2)
    cap = rows[d-1]["cumulative_mass"] + rows[d]["mass"] * factor
    require(cap < n, "nontrivial projected bound")
    print(json.dumps(dict(projected_states=n, symmetry_orbits=orbit_count,
          fixed_histogram=dict(sorted(fixed.items())), suffix_factor_by_last_move=sums,
          max_suffix_factor=factor, ball10_upper=cap,
          outside_ball10_lower=n-cap, outside_fraction=(n-cap)/n,
          scope="Corner+edge projection only; assumes legal product census. "
                "Counts ≥11 projected turns, not ≥24 full turns. "
                "Suffix bound overcounts collisions."), indent=2))


if __name__=="__main__":
    main()
