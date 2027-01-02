# Checkerboard blocks intersecting selected slices

Fix the physical frame and one of the 24 named side-0 palettes z. A block
is an orbit of a full visible state under one checkerboard subgroup H.
The 11,520 core actions are distinguished by corners and the 81 trit
actions by edges, so H acts freely on legal full states. Its order is
933,120 in the native model.

Let m be the number of images of z under H on the selected 12 centers.
Orbit-stabilizer gives 933,120 / m actions preserving z. Every H block
meeting the slice therefore contributes exactly 933,120 / m states to
it. Divide the native slice population, 1,019,744,590,233,600,000, by
this number to count the blocks meeting that slice.

For the B side, m is 27 or 81, giving 29,506,498,560,000 to
88,519,495,680,000 blocks per selected slice. For A, m ranges from
1,920 to 11,520 and the count ranges from 2,098,239,897,600,000 to
12,589,439,385,600,000. A block may meet more than one selected slice,
so these counts cannot be added without a separate overlap calculation.

A single entry of cost at most 10 can cover a whole block at budget 21
using the subgroup's diameter-11 paths. Two suitable entries of cost
at most 11 can do so with 10-turn tails under the checked offset test.
For direct budget 23 the corresponding entry limits are 12 and 13.
These are sufficient conditions. They do not establish that such entries
exist for every block. The census uses the native legal-product and
factorization premises and has no new Lean proof.

From `lower/h200`, run
`python3 -B center-fibers-audit/selected_block_census.py` and compare
with `center-fibers-audit/selected-block-census.json`.
