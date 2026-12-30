# Two counts for the 32-turn question

[Mass.lean](../lean/Fto/Mass.lean) checks two separate implications. Both
use the conditional interpretation of the published 22-turn tail in
[the upper-bound report](README.md#counting-the-unresolved-positions).
Neither proves 32.

## Exact fractional congestion

Use the same scaled loads, injections and split as in Counting.refined.
For any set of labels let w count its target projections with multiplicity
and n count depth-ten projections whose entire mask lies in that set.
The following inputs to Mass.Census follow from the external
[mask histogram](results/analysis.log) and [label weights](hitting.cpp).
Label zero is unused and can be omitted.

* Each used label weighs at least 36 and every mask is nonempty.
* The 13 lightest labels weigh 1,764 together. Below that weight only
  masks of size at most 12 fit, totalling 16,713,780 projections.
* The 19 lightest weigh 3,492. Below that weight masks have size at most
  18, totalling 1,809,459,732 projections.
* Below 5,472 at least one label other than label 20 is missing since
  label 20 weighs 36 and the full weight is 5,508. Each such omission
  loses at least 3,097,543,488 projections, leaving at most 3,520,003,068.
* Below 5,508 at least one label is missing, losing at least 1,714,706,712
  projections from the total 6,617,546,556.

Mass.ratio proves 5,508 n ≤ 6,617,546,556 w. Equality holds for the full
set. Mass.fractional keeps the denominator through the layer sum and gives

    floor(6,617,546,556 × 307,422,631,139 / 5,508) + 20,576,747,520
    = 369,350,705,749,287,063.

This saves 83,050,994,034 over the earlier bound and requires no exhaustive
subset transform. The histogram interpretation and all physical assumptions
of the original charge argument remain external.

## Double counting distinct terminals

Keep all starts with both sides at depth at least ten except (11,11),
already solved directly. Use fixed-corner positions throughout. Choose
up to 13 distinct side-tagged terminals per start by shortest ten-turn
words. Use no words on a depth-eleven side. Count the fingerprints from
[routes.rs](routes.rs), taking 13 when more are available. For large masks
one word per label suffices. The [census](results/routes.log) gives the
only short rows and their maximum contribution to a deficit from 13.

| Length | Rows | Deficit |
| ---: | ---: | ---: |
| 4 | 414,720 | 3,732,480 |
| 8 | 898,560 | 4,492,800 |
| 12 | 1,382,400 | 1,382,400 |

Restrict the row list to starts outside 32. Each endpoint must be outside
22 by concatenation. Keep the side tag even for positions in both targets.
Mass.incidence bounds the length U of this restricted list by

    13 U ≤ 614,845,262,278 C + B + 9,607,680.

Here C is any nonnegative integer. B bounds the sum over distinct hard
tagged terminals of max(0, incoming count − C). Lean counts occurrences
with repetition across rows, so collisions are charged in full. The
external fingerprint argument is needed to use the census with distinct
witnesses. No probabilistic independence is used.

A sufficient new computation would fix the witnesses for every retained
start before restricting to hard starts, count arrivals by full tagged
terminal and sum the excess over **all** columns. Deleting rows decreases
each incoming count and deleting columns removes nonnegative terms. This
gives a valid B without testing distance 22 or 32. If witness selection
ignores corners, all 960 corner choices map bijectively through each word
to the 960 terminal choices in the fixed frame. In that case one can count
non-corner arrivals and multiply the resulting excess by 960 once. This
shortcut requires verification of that bijection for the frame convention.

The incoming census is outstanding. For scale, C = 100,000 and B = 0
would imply U ≤ 4,729,578,941,339,052. This is an illustration only.
The row histogram alone gives no such cap.

## Extending the count to 33

The [deeper census](results/routes32.log) stops at 33 distinct side-tagged
signatures per projection. Exclude the two previously certified direct
sets. In the last column of the histogram, all rows through length 12
are removed, and 156,556,800 rows remain below 33. Their total deficit
from 33 is 485,015,040.

Mass.shortageBound proves the deficit calculation by summing prefix counts.
Mass.deepIncidence gives the following inequality for a list of U unresolved
starts with incoming excess at most B over cap C.

    33 U ≤ 614,845,262,278 C + B + 485,015,040.

If every short row is accounted for, ManyRoutes.incidence removes the
last term. Its premise allows a direct solution or a ten-turn word with
a 22-turn finish. The [transfer](results/deep32-transfer.log) and
[direct checks](results/deep-check.log) provide evidence for this premise.
A new congestion estimate is necessary for these inequalities to give a
numerical improvement. The hard-terminal count and the census are external.

## A variable cutoff

[ManyRoutes.beyond](../lean/Fto/ExtendedRoutes.lean) permits a cutoff k.
If each row of length at most k has a direct proof, a short route to a
verified finish or membership in the shared start list, then

    (k + 1) U ≤ 614,845,262,278 C + B.

The theorem fromShared also accepts symmetry images of any of the 669
verified shared finishes. At k = 40 the [transfer](results/fold40-check.log)
provides external evidence for the short rows. The incoming counts,
the hard-terminal bound and the link from the census to the short-row
hypothesis still need independent justification.
