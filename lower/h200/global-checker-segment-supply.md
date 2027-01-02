# Costed multi-segment supply on the selected slices

Consider routes from any goal frame of the form
`p H_A u H_B` or `p H_B u H_A`, with an arbitrary prefix p,
an arbitrary seam u, and two labelled checkerboard actions priced by
their shortest internal distances. The sum of the four charges must
be at most T. The prefix and seam length caps are P and U.

The computation bounds supply for all such routes without expanding
full states. It projects onto each 12-site center side, forgets color
names, and quotients the resulting 15,400 balanced partitions by the
288 side-preserving paired actions. The selected set is color-name
complete and invariant under these actions, as checked by `quotient`.
The union over sides and orders is an upper bound on selected states.

## Normalization and counting

A prefix may be reduced using same-face combinations and commuting
opposite faces, giving a trace-normal word no longer than the original.
The program counts such words on the actual projected partitions before
quotienting, so the face order need not be symmetry invariant.

For a seam, first combine consecutive turns of the same face. Absorb
its first turn into the left factor whenever it is on the left board,
or its last turn into the right factor whenever it is on the right
board. Repeat until the seam is empty or starts on the right board and
ends on the left board. Combining a factor with a turn costs at most
one extra turn. Thus the resulting charged total never increases.
The DP allows every such nonempty seam of length 2 through U with no
consecutive same face. The backward recurrence retains the last face
and the exact second-factor price. The first-factor transition then
contracts these counts, retaining its exact price. All projected action
multiplicities are kept. A normalized route yields a counted tuple;
distinct tuples may reach the same state.

For the selected saturation, the two sides contain 6,912 named palettes
each. Their union has 13,965,133,586,362,269,696,000 full states under
the legal-product census. If its uncovered subset has size L, each hole
is a paired image of a hole in the original 24 named slices, since the
route family is invariant under all 576 paired actions. Hence at least
ceil(L/576) original states are uncovered. This division is conservative
and does not assume free symmetry action.

## Results

| T | P | U | Saturated tuple upper / population | Original holes at least |
| --- | --- | --- | --- | --- |
| 23 | 6 | 2 | 3.001605% | 96.091397% |
| 23 | 6 | 3 | 17.183324% | 82.042287% |
| 23 | 6 | 4 | 82.512161% | 17.324316% |
| 21 | 8 | 4 | 74.598410% | 25.164069% |

For T=23 and U=4 the count becomes inconclusive at P=7. For U=5
it is already inconclusive at P=6. These are failures of the tuple
upper bound to veto the family, not demonstrated reach. No full-state
solves are credited. The P=0, U≤2 result agrees exactly with the
previous two-factor projection. A separate direct enumeration checks
both sides and orders at factor price ≤1, prefix ≤1, seam ≤3.

The group factors, shortest prices, partition census and legal-product
population are native computational premises. The DP uses integer
counts, with 128-bit final accumulation. No Lean linkage of this
enumeration or unrestricted distance exclusion is claimed.

## Shared prefix and seam charge

The same recurrence also bounds the larger family with `|p| + |u| <= D`,
allowing the arbitrary-turn budget to move between prefix and seam. The
prefix and seam are normalized independently, and seam absorption cannot
increase either their combined charge or the total charge. The two
checkerboard actions still pay their individual labelled shortest prices.
The script sums the projected tuple counts over all normalized length pairs
with `p + u <= D`; a one-turn seam is always absorbed. It checks every
previous fixed-cap row against the frozen output. Counts retain multiplicity.

| Total budget | Shared cap | Saturated tuple upper / population | Original holes at least |
| --- | --- | --- | --- |
| 21 | 8 | 3.160514% | 95.933974% |
| 21 | 9 | 14.191975% | 85.005664% |
| 23 | 8 | 24.229216% | 75.062278% |
| 23 | 9 | 164.685387% | 0% |

The last row is an untruncated tuple ratio and is inconclusive. The
original-hole bound is for the aggregate of the original 24 named slices,
using symmetry saturation and division by 576 as above. It is not a bound
on unrestricted distance. In particular, arbitrary longer interleaved
heads followed by a cheap tail are not excluded.

Reproduce the shared-charge table with

```sh
python3 -B global_checker_shared_charge.py
```

Reproduce from `lower/h200` with

```sh
python3 -B global_checker_segment_supply.py
python3 -B global_checker_segment_supply_audit.py
```
