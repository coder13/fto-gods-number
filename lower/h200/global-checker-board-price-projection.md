# Joint board-price and head-price gate

This extends the priced named-center projection to retain the sum of
shortest subgroup-action prices on each board, together with a flag
recording whether the maximum head-run price is ≤2, 3, or ≥4. It gives a scoped
upper bound on route supply. It does not produce new solutions.

## Gate

For each of the 24 named slices, start with the upper bound for the
union of ≤7 runs and ≤16 head followed by one run at total ≤21.
Normalize each board run to its shortest subgroup price. Any remaining
route has head price ≥17 and final run price ≤4. For exactly 8 or 9
runs, additionally admit a route when either its cheaper board has
total price ≤q, or every head run has price ≤3. The final run is
included in the board total and excluded from the head condition.

The DP projects onto the 12 named center colors, sums over both starting
boards and all 12 goal frames, and uses the same 288 side-preserving
symmetries as the previous projection. It tracks the two board prices
and the maximum head-run price category. At each named target, sum the corresponding
orbit masses divided by orbit size. This counts labelled route tuples.
The number of distinct full states is no greater than this count.

When using separate caps q8 and q9, add the exact 8-run bucket to the
exact 9-run bucket. The script subtracts the 8-run count under q9 from
the cumulative 8–9 count under q9. This avoids counting the 8-run
bucket twice. The prior union may overlap the added buckets, which only
makes the bound conservative.

| q8 | q9 | Minimum outside union | Maximum outside union |
| ---: | ---: | ---: | ---: |
| 4 | 4 | 22.173620% | 26.830082% |
| 5 | 4 | 20.003920% | 25.050133% |
| 5 | 5 | 13.217809% | 19.497089% |
| 6 | 4 | 15.051368% | 20.318947% |
| 6 | 5 | 8.265257% | 14.765903% |

The table subtracts up to 576 states per slice for the B03 orbit
removed by B03_PATCH.md. For example, the q8=q9=5 gate leaves at least
134,787,894,496,150,785 states in each named slice outside the union.
Any ≤21 solution for these states must use ≥10 normalized runs, or
use 8–9 runs with both board prices ≥6 and at least one head run
priced ≥4. The statement is a necessary condition, conditional on
native projection and legal-product counts. It does not establish that
such solutions exist. The patched global reduction still needs ≤21
coverage of T minus B03, along with the separately checked bypasses.

## Reproduction

Run `python3 -B global_checker_board_price_projection.py` from
lower/h200. The recorded run took about 10.7 seconds. The script
checks that summing the board-price histogram recovers the previous
named projection for the 8–9-run slices, and that its
head-price categories recover the previous short-head projection through 11 runs.
Exact integer rows are in results/global-checker-board-price-projection.json.

The numerical census and subgroup price tables remain native
computational premises. This is not a Lean proof of the numeric
census or a certificate for any additional solved state. It does
not rule out unrestricted 21- or 23-turn paths.

## Extension through eleven runs

The DP also splits the head-price flag into maximum head-run price
≤2, exactly 3, and ≥4. Extend the preceding union as follows.

- At 8–9 runs admit routes with cheaper board ≤4 or all head runs ≤3.
- At 10–11 runs admit routes with cheaper board ≤4 or all head runs ≤2.

The disjoint run-count buckets give at least **21.447155%** of every
named slice outside the extended union, after the conservative B03
subtraction. The smallest integer remainder is
218,706,202,987,901,903 if computed from the exact rows in
`extended_profiles` for caps (4,4,4,2). The JSON is authoritative.

Consequently a ≤21 solution for those remaining states must have
≥12 runs, or 10–11 runs with some head run priced ≥3, or 8–9 runs
with both board prices ≥5 and some head run priced ≥4. The 10–11
cheap-board ≤4 branch is empty because each board has at least five
nonidentity runs. This is a necessary condition under the native census.

The program also evaluates a 12–13-run head-price ≤2 extension. Its
bound falls to zero on some slices, so that extension does not give a
uniform positive remainder. The 10–11-run checks reproduce the prior
short-head projection exactly.
