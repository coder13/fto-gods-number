# Priced many-run projection after the B03 patch

This is a scoped upper bound on route supply, not a distance lower bound.
The revised obligation excludes the paired B03 orbit as described in
B03_PATCH.md. Its separately verified bypasses and the original ≤2
entrance argument are needed for the global conditional implication.

## Predicate and accounting

Use the 24 named slices and native legal-product population
N = 1,019,744,590,233,600,000 per slice. Normalize consecutive turns
on the same board to a shortest subgroup action. A route of cost ≤21
not already in the low-head/one-run class has head cost ≥17 and final
run price ≤4. The prior union bound also includes every route of at
most seven runs. See global-checker-joint-named-projection.md for
terminal absorption and the prior bound.

For the remaining routes, fix the exact run count and starting board.
Project onto the named colors of the fixed center side. Each run
contributes a labelled subgroup action at its exact shortest price.
The 288 side-preserving symmetries conjugate board generators to
themselves and permute the 12 goal frames. Aggregate DP mass by named
palette orbit, head price, and number of head runs exceeding a price
cap. Divide by the target orbit size to obtain the exact number of
projected tuples for the named palette. A final action of price 1–4
is appended separately. Each full-state route supplies a tuple, while
different tuples can reach the same state. Thus tuple counts bound
distinct full-state supply from above.

Add only the 8- and 9-run buckets to the prior union bound. The
following lower bounds on missing states use the saved prior per-slice
upper bounds and subtract up to 576 states per slice for the removed
B03 orbit. This conservative subtraction does not assume the orbit
meets every slice.

| Additional allowed routes | Minimum fraction still outside union |
| --- | ---: |
| 8–9 runs, all head runs priced ≤3 | 25.071566% |
| 8 runs, all head runs ≤4, or 9 runs, all head runs ≤3 | 13.082237% |
| 8 runs, at most one head run >3, or 9 runs, all head runs ≤3 | 8.556887% |

Percentages are rounded for display. The first row means any ≤21
solution for those remaining states needs ≥10 runs or a head run
priced ≥4 in an 8- or 9-run route. The second row instead forces ≥10
runs, an 8-run route with a head run ≥5, or a 9-run route with a
head run ≥4. These are conditional necessities if a solution exists.

As a cross-check, with the coordinator's stronger ≥31.8543% prior
uniform remainder, the first row gives ≥25.7838% before removing
B03, by subtracting at most 6.070465% of N in additional tuples.
The table uses the locally reproducible prior bound instead.

## Reproduction and limits

Run `python3 -B global_checker_short_head_projection.py` in
lower/h200. The script checks generator conjugation, orbit divisibility,
monotonicity in price caps and exception counts, and 320 shallow
comparisons against direct labelled enumeration. The recorded native
run took about 32 seconds including controls. Exact integers and all
24 slice rows are in results/global-checker-short-head-projection.json.

The orbit quotient, subgroup BFS prices and legal-product population
are native computational premises. The DP does not reconstruct full
states or certify any additional solved states. B03's 21 exclusion is
conditional on its native exhaustive decision. None of these counts
rules out unrestricted ≤21 or ≤23 solutions, nor supplies a universal
route. Larger price caps and ten or more runs exceed the useful
capacity range of this projection.
