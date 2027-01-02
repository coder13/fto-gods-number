# Sharing the search between inverse scrambles

The [face-class refinement](GLOBAL_PAIR_TYPES.md) improves this schedule
on 2,803 self-inverse edge classes and establishes a limit for the
unrestricted inversion rule.

Two questions have different answers. How many families have we solved?
How many families would a complete search need to use as inputs?

The [original audit](results/global-inverse-counts.txt) counts 1,663 complete
families, including 215 derived by reusing short solutions. The [edge
schedule](results/global-edge-pairs.json) requires 28,779,218,471,614,428
inputs before accounting for prior coverage, under an exhaustive scan
that keeps both directions. A family can still need to be scanned when
we know a solution for every one of its starts. Its other solutions may
be the only way to reach a particular inverse scramble in the other half.

## Why the pairing works

Write S for solved and let W be the site permutation of a scramble.
The forward and inverse scrambles give S W and S W⁻¹. Their edge rows
determine one another, because all twelve edge labels are distinct.
The two colourings of the centres need not determine one another.
Interchanging identical centre pieces in a labelled permutation
leaves the forward colours alone but can change the reverse colours.
So we keep the actual sequence of turns and reverse it, inverting each
turn. See the [limits of direct inversion](six_inverse_count.md).

A symmetry sends an edge permutation E to a E b. Its inverse is
b⁻¹ E⁻¹ a⁻¹. The test checks closure of all 576 pairs under this
operation. Therefore inversion pairs the **edge classes** even when
the full state has no unique inverse. The 12 solved orientations are
also available by pure colour maps. This lets us use the same canonical
edge class regardless of the final frame.

For each pair of distinct edge classes, keep the side with fewer body
families, breaking ties by the number of centre partition batches and
then the edge row. Keep every self-inverse edge class. The 416,888 edge
classes split into 205,509 pairs and 5,870 singletons. Burnside counting
over the symmetries fixing each edge assigns every body to exactly one
class. The sums agree with the separate global censuses.

| Unit | Before | Inputs after pairing |
|---|---:|---:|
| Edge classes | 416,888 | 211,379 |
| Body families | 56,800,010,473,823,856 | 28,779,218,471,614,428 |
| Batches ignoring centre colour names | 98,611,144,325,792 | 49,963,930,438,166 |

The third line describes scheduling groups. Each group still has up to
576 centre assignments with their own corner outcomes. The
[shared worker](GLOBAL_PALETTE.md) has passed shallow CPU controls.
Its cost is unknown at depth 23.

[Lean](../../lean/Fto/Lower/GlobalInverse.lean) proves the two-direction
scan equivalence for any ranking of endpoints. Normalization uses distinct
site labels, so the forward and reverse actions are both preserved.
The native schedule and the large coverage counts have separate
computational checks. The theorem does not certify the GPU implementation.

## What changes in the worker

For a hit that solves x via a solution w to frame f, replay w from
solved as a scramble. The inverse of w solves that second start. With
all hits retained and both sides replayed, a complete scan can recover
both endpoints. Keeping only one solution per corner, merging repeated
hits, or stopping when the forward family is solved can lose reverse
answers. A missing positive still needs an exhaustive exclusion.

The CPU build of the original worker in unmerged mode scanned 518 of
790 reachable body families through depth four. The direct hits covered
518 full-state orbits. Including the reverse hits recovered all 790
found by unrestricted enumeration. A second test without quotienting
the resulting states recovered all 451,980 oriented endpoints through
four turns, versus 295,308 in one direction. The tests use different
tie breakers. They are correctness controls, with no speed claim at 23.

## Coverage from the saved solutions

The [counts](results/global-inverse-counts.txt) give, in order, the stage,
families touched, families complete, positions modulo rotations and
full-state symmetry classes. Stages overlap. Use the union row for totals.

* The native replay checks 16,737,992 supplied solutions, including
  repeats. The original 1,448 full ledgers are reconstructed with
  `orbit_feed.py`. The separate individual records include the [49
  subsequent answers](results/global-inverse-extra.tsv) and 334 hits
  from the shared worker.
* For each full ledger, move the starting position once. To solve the
  neighbour, prepend the inverse turn to the original solution. Combine
  or cancel matching faces, optionally after commuting with the first
  turn. A bit records whether the result fits in 22, so a further step
  stays within 23. The second pass never expands a newly set 23-only bit.
  The [Lean neighbour lemmas](../../lean/Fto/Lower/Neighbor.lean) justify
  these local transformations.
* Every destination uses a canonical edge and centre row. Transport the
  corner by the same symmetry and close it under the destination body's
  stabilizer. For a stabilizer of order h and k distinct marked corner
  rows, the family contributes k × 48 / h positions modulo rotations.
  Burnside counting within those rows gives the separate orbit count.
* The inverse pass replays every saved solution from solved and merges
  the resulting full positions with this set. Reversal alone touches
  978,402 families. It adds 100,209,812 positions beyond the two-step
  stage and no further complete families. The 215 new complete families
  come from the two neighbour passes. The [family list](results/global-inverse-completed.tsv)
  distinguishes original and derived coverage.

## A40 cost model

The archived family 1245 depth-23 sample advanced from 24 to 96 openings
in about 98.08 seconds. A generic normal split-four search has 34,752
openings. Applying 1.3622 seconds per opening gives 13.15 A40-hours per
full family, or roughly 7.47 × 10¹⁷ hours separately and 3.78 × 10¹⁷
hours with the paired input count. Both are scale comparisons using
one sample. They omit setup, any early stops, extra transfer and replay
costs, and changes in the mix of searches. An unmerged depth-23 A40 run
has yet to be measured.

## Reproduce on CPU

The last two commands check the [current workload](GLOBAL_GAPS.md),
which includes later solutions. The preceding comparisons reproduce
the original 1,663-family result.

Use a fresh temporary directory and the pinned repository inputs.

```sh
set -eu
(cd lean && lake build Fto.Lower.GlobalInverse)
cd lower/h200
work=$(mktemp -d)
python3 -B global_pair_test.py
python3 -B global_pair_worker.py
python3 -B global_edge_pairs.py > "$work/pairs.json"
cmp "$work/pairs.json" results/global-edge-pairs.json
python3 -B orbit_feed.py "$work/ledgers"
python3 -B global_inverse.py "$work/ledgers" "$work/audit"
c++ -std=c++17 -O3 global_inverse.cpp -o "$work/audit/audit"
(cd "$work/audit" && ./audit > counts.txt)
cmp "$work/audit/counts.txt" results/global-inverse-counts.txt
cmp "$work/audit/completed.tsv" results/global-inverse-completed.tsv
python3 -B global_workload.py > "$work/workload.json"
cmp "$work/workload.json" results/global-workload.json
```
