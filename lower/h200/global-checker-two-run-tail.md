# Charged two-run tails on fixed-edge stripes

Fix a physical edge and one named center palette. A stripe has
369,600 × 11,520 = 4,257,792,000 legal states under the native product
model. A head is a physical state reached by a charged word from a
specified goal frame. Append two nonempty runs on opposite boards.

## Exact endpoint join

For a head x and the stripe edge E, the two trits must have product
equal to the relative edge permutation from x to E. Both boards have
81 trits. The native edge products have 6,561 distinct keys in each
order, so the edge fixes at most one pair. The implementation retains
81-bit masks and intersects them with price-feasible trits.

Fix that pair. The core of the board opposite the selected side acts
on the selected centers. The other core and both fixed trits give a
specified center transporter problem. Recover all admissible cores
using an inverse palette index. The other core is free, subject to
its exact price. Replay each full action, deduplicate by the entire
60-site state, and keep the cheapest charged receipt. For a single
full target rather than a stripe, the regular 11,520-element corner
action recovers the second core instead of enumerating it. Both
implementations check the remaining physical sites.

For any head, order and budget, completeness follows by factoring
each possible run into its unique core and trit. The edge test keeps
the trits of every valid pair, the center transporter keeps its active
core, and the endpoint replay keeps the resulting state. The converse
follows from the actual subgroup words and the full-state replay.
This is a native algorithm and argument, not a Lean linkage.

## Small controls and actual union

The frozen fixture contains the first positive for each of B04, B06,
B09, B0a and B0d. Five charged heads per stripe, including four
one-move substitutions, were checked in both orders. Each output
matched direct full-permutation enumeration at the same remaining
budget. All 12 retained endpoint words passed native and geometric
replay. The five stripe counts were 1, 2, 1, 6 and 2, respectively.
Every endpoint overlaps the pinned positive and fixed-schedule
catalogues under paired symmetry. No new orbit is credited. The
four substituted heads added zero in each stripe.

The fixture heads have 16–19 turns and 2–5 turns left. The separate
single-target control also compares 50 diagnostic queries, ten
changed-center controls and two planted order controls against
full-permutation enumeration. Runtime varies. The latest stripe run
including compilation-free setup, direct controls and replay took
about 5.4 seconds. This small Python test is not a production
throughput estimate.

## Capacity per charged head

Let n_s[t,d] count nonidentity full actions of price d at trit t on
board s. For a fixed head and order the edge permits at most one
trit pair t,u. The selected-center transporter has size at most 18.
An upper bound at tail budget C is therefore

    max_(s != v, t, u) sum_(d >= 1) min(18,n_s[t,d])
                                      sum_(e >= 1, e+d <= C) n_v[u,e].

The active core is on s. This ignores edge-pair feasibility and
duplicates, so it can only overestimate distinct endpoints.

| Tail budget | Endpoints per head and order, at most | Head-orders needed for a stripe, at least |
|---:|---:|---:|
| 2 | 1 | 4,257,792,000 |
| 3 | 2 | 2,128,896,000 |
| 4 | 13 | 327,522,462 |
| 5 | 48 | 88,704,000 |
| 6 | 238 | 17,889,883 |
| 7 | 1,104 | 3,856,696 |
| 8 | 4,866 | 875,009 |

For example, heads costing at least 17 leave at most four turns at
total budget 21. Even granting both orders for every head, at least
163,761,231 heads are needed to cover a stripe by this two-run
family alone. This is a lower bound on the number of heads, not
a claim that they exist. Heads can serve multiple stripes, so the
bound cannot be multiplied across stripes without further accounting.
It does not cover other tail lengths or arbitrary routes.

Reproduce from `lower/h200` with

    python3 -B global_checker_two_run_tail.py
    python3 -B global_checker_two_run_stripe.py
    python3 -B global_checker_two_run_tail_capacity.py
    python3 -B global_checker_two_run_stripe_audit.py /path/to/B-selected-positive.tsv

For the last command pass the path to the frozen
`B-selected-positive.tsv` with its sibling `B03.tsv`. The audit
checks the source hash and reports only overlap against the named
inputs. The other historical inventories remain outside its scope.
