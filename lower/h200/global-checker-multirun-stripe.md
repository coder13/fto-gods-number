# Costed multi-run stripes

A schedule fixes the goal frame, initial board, and one edge trit per
nonempty alternating run. A stripe fixes the physical edge and one center
palette. The other center palette and the 11,520 visible corner coordinates
are free. Under the native legal-product premise its size is
369,600 × 11,520 = 4,257,792,000. Different schedules can overlap.

## Generator

Write each run as its core action times its edge trit. The native subgroup
has 11,520 × 81 distinct actions, with exact labelled shortest prices.
On center side s, same-side trits and opposite-side cores act trivially.
Thus after fixing the trits, its color equation involves only the s-cores
and fixed intervening opposite trits. The edge equation depends only on
the trits. Both center equations and the edge equation are necessary.
They are sufficient once the corner product is computed from the
interleaved cores and the goal frame is applied.

`global_checker_multirun_join.py` enumerates each center equation by
meeting forward and backward at a palette, preserving all ties and actual
run prices. Joining the two priced lists and evaluating the full corner
product gives all reachable corners for that schedule, when complete.
The independent one-sided transporter method checks the shallow
controls. `global_checker_multirun_stripe.py` instead fixes only side 0,
enumerates side-1 cores once, and unions by the exact pair
(side-1 palette, framed corner), retaining the cheapest witness.
Its cost convolution counts affordable tuples before deduplication.
Work caps explicitly mark an incomplete scan. The resulting positive
witnesses remain sound, but incomplete scans cannot exclude anything.

Four planted 9/11-run cases with run price at most 3 completed.
The resulting stripes contained 448, 1,792, 192 and 2,944 distinct
states respectively, with no complete palette. These are selected
planted inputs, not a representative sample. At price at most 4, three
scans hit the 10,000-product cap and one completed with 192 states.
All emitted states were native full-state replayed; up to 16 per row
were also geometrically replayed. The JSON pins the targets, trits,
output hashes, prices, counts and completion flags. The TSV contains
sample solving words. Do not sum rows as global coverage.

A separate eight-target planted transfer kept the same edge and side-0
palette. Caching the complete side-0 list saved 742 of 1,304 half-nodes
and gave identical priced corner maps. The small timing includes replay
and is not a production speed estimate.

## Uniform capacity veto for short runs

For each trit t, let h_t[d] count nonidentity subgroup actions of exact
price d and trit t. For prices 1, 2, 3 the coefficientwise maximal
polynomials, on either board, are

    P(x) = 2x² + 2x³
    Q(x) = x + 6x³.

Every h_t is coefficientwise dominated by P or Q through price 3.
This is checked by the native subgroup census and an independent
full-permutation breadth-first search through depth 3. For k runs and
budget T, any fixed schedule has at most

    max_(0 ≤ i ≤ k) sum_{d ≤ T} [x^d] P(x)^i Q(x)^(k-i)

affordable core tuples. Every tuple gives at most one full state in
the fixed frame. The bound ignores the edge and center equations and
all collisions, so it is an upper bound even for a whole stripe.
Taking the maximum over every possible k gives 25,612,951 at T=23
(0.601555% of the stripe), and 5,081,671 at T=21 (0.119350%).
Consequently a union covering a stripe needs at least 167 and 838
distinct frame/starting-board/trit schedules respectively. The bound
also covers the trivial zero- and one-run cases. It does not exclude
using more schedules, longer runs or other route grammars.

All prices, factor actions and the legal-product population are native
computational premises. These results have no new Lean linkage and
prove no unrestricted diameter statement.

## Reproduce

From `lower/h200` run

```sh
python3 -B global_checker_multirun_stripe_bound.py
python3 -B global_checker_multirun_join_control.py
python3 -B global_checker_multirun_stripe_control.py
python3 -B global_checker_multirun_transfer_control.py
```
