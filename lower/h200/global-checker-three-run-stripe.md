# Priced three-run stripe gate

The target owns a fixed edge and one named center palette. The remaining
center palette and 11,520 corners are free. The native stripe population
is 4,257,792,000. A head has a charged physical word from a goal frame.
Append exactly three alternating nonempty runs.

## Exact construction

For each first trit a, the remaining edge equation is a two-run
lookup. The last two trits have at most one matching pair in either
order. Enumerate only affordable first actions with trit a. The exact
two-run stripe join then recovers the admissible selected-center core,
enumerates the other core within the remaining price, and replays
all sites. Keep the cheapest receipt per full state.

All trits of any valid route survive the edge lookup. All its cores
survive the price and selected-center tests. Conversely every retained
state has a word with the stated cost. The implementation checks the
full physical state and deduplicates. This argument assumes the native
core/trit factorization and price tables.

## Target-owned upper gate

For each compatible triple of trits and exact prices, let n_i be the
number of full actions at run i. At least one run has its core acting
on the selected center side. Fix all other actions. The possible cores
at that run form a subset of a transporter, of size at most 18.
The last such run can use the actual stabilizer of the target palette
pulled back through the later fixed trits. Take the minimum of these
bounds over the active runs, multiply by the other n_i, and sum over
affordable profiles. This overcounts collisions. A zero bound excludes
this tail from this head. A positive bound is not a solution.

The uniform bound in global_checker_three_run_stripe_capacity.py additionally
relaxes the last two trits using price-wise maxima. It uses at most
one last-trit pair for each first trit and edge. It gives the following
limits per head and order.

| Tail budget | Endpoint upper | Heads needed if both orders allowed |
|---:|---:|---:|
| 6 | 5,064 | 420,399 |
| 10 | 5,691,326 | 375 |
| 12 | 104,210,029 | 21 |

These are necessary head counts for this route family to cover an
entire stripe. They do not establish existence of heads. A head can
serve multiple stripes, so the counts cannot be summed across stripes.

## Bounded controls

The five frozen B04/B06/B09/B0a/B0d heads cut before the last three
runs cost 15–18 turns. Both orders matched direct full-permutation
enumeration at the remaining budget. Their endpoint counts were
1, 3, 1, 6 and 2. One B06 endpoint is outside the pinned positive,
B03, fixed-schedule and two-run catalogues after paired symmetry.
All 13 passed native and geometric replay. Other inventories remain
unreconciled. The B06 receipt is in the audit JSON.

A separate cut at exactly 11 turns tested only the upper gate on
these five words. At total budgets 21 and 23, only B04 had a nonzero
bound in either order, 1,239 and 26,282 respectively. This is a
selected control, not a bound over all eleven-turn heads.

The three-run fixture, direct controls and replay took about 19.5
seconds in one local run, including 1.8 seconds of setup. Direct
enumeration accounted for about 17.6 seconds. These timings do not
measure a complete slice search.

Reproduce from lower/h200

    python3 -B global_checker_three_run_stripe.py
    python3 -B global_checker_three_run_stripe_capacity.py
    python3 -B global_checker_three_run_stripe_audit.py /path/to/B-selected-positive.tsv

The audit requires the pinned positive file and its sibling B03.tsv.
No full-slice or global coverage is claimed.
