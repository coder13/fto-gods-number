# Testing a proposed set of intermediate patterns

The [shared catalogue and first-block test](global-frontier-catalog.md)
strengthens the 11+12 requirement from 195 to 970 entries and tests a
new ranking. The numbers below are the baseline before that change.

A necessary condition for a two-phase construction is that it can
deliver enough distinct positions to **each** centre pattern. Total
path counts across the puzzle can be misleading. This test rules out
particular plans before investing in full joins. It cannot certify
coverage or rule out solutions outside those plans.

## Count paths in both directions

A centre pattern retains only the two partitions into triples.
There are 15,400² patterns and 4,946,728 orbits under spatial symmetry.
For each pattern, after pure frame relabelling, the number of positions
to cover is

    N = 48 × 239,500,800 × 11,520 = 132,434,362,368,000.

The twelve solved frames produce the same counts after this
normalization. For a position and its pure relabellings the legal
moves and distances agree. All pattern sets used as intermediates
are unions of spatial orbits, so rotating a solution cannot bypass a
missing endpoint class.

A shortest scramble can be written as blocks on the four opposite
face pairs. Within a block, commute the two faces and combine turns
on the same face. Each face occurs at most once. Neighboring blocks
use different pairs. The number of normal scrambles at successive
lengths starts with 1, 16, 208. From length 3 onward it is twelve
times the sum of the last two counts. This argument applies to each
half separately since shortening either half preserves its endpoints.

The [counter](global_frontier_gates.cpp) works on a vector indexed
by pattern orbits. Write A for the sum of the sixteen single-turn
operators and C for the sum of sixteen opposite-pair products, one
order per product. Applying either sum to a symmetric vector gives
a symmetric vector. To see the recurrence, let X be a turn on one
face and put T = X + X². The identity T² = 2I + T gives

    (I + tT)⁻¹ = ((1 + t)I − tT) / D,    D = 1 + t − 2t².

For an opposite pair i, let Mᵢ be the product of the two factors
I + tT on that pair. If F sums all normal paths including the empty
path, the nonempty paths starting on pair i satisfy
Fᵢ = (Mᵢ − I)(F − Fᵢ). Since F = I + Σ Fᵢ, multiplying by D² gives

    [(1 + 2t + 13t² + 12t³ − 12t⁴)I − t(1+t)A + t²C] F = D² I.

This computes the counts at all lengths using four previous layers.
The native calculation checks the orbit-weighted total at each
layer, the minimum distances and the agreement between forward and
reverse totals. The unrestricted control uses an indicator at home
and a cumulative radius of 23.

## How many distinct intermediate orbits are necessary?

Run the recurrence from home and from the four most distant centre
patterns, all at distance ten. Let Sᵢ(d) count normal prefixes of
length at most d per member of orbit i from home, mᵢ be its size,
and Rᵢ(k) count normal suffixes of length at most k per member reaching
the set of four. Let W(k) count unrestricted normal suffixes through k.
Reversing a path and reordering each opposite pair preserves its
transformation and path counts.

For an intermediate orbit i at split d + (23−d), count at most
mᵢ Sᵢ(d) W(23−d) starts overall and mᵢ Sᵢ(d) Rᵢ(23−d) in those
four patterns. This grants every pair of halves a distinct endpoint.
Sorting each column separately and taking the shortest initial
segment with enough volume gives two necessary lower bounds on
the number of intermediate orbits.

| From solved | Remaining | Overall | Four distant patterns |
|---:|---:|---:|---:|
| 11 | 12 | 35 | 49 |
| 12 | 11 | 205 | 265 |
| 13 | 10 | 656 | 703 |
| 14 | 9 | 1,262 | 499 |
| 15 | 8 | 1,684 | 216 |
| 16 | 7 | 1,943 | 68 |

For a variable split from l to h the first term uses all prefixes
through l. For d > l, charge only Sᵢ(d) − Sᵢ(d−1) with the matching
remaining budget. A shorter prefix could already take the longer
suffix. With splits 13–15 the bounds are 224 and 129. With 11–16
they are 20 and 24. The sets attaining the two estimates may differ.

## Selection and duplicate check

For a concrete 11+12 plan, [rank the intermediate orbits](results/global-frontier-middle.tsv)
by the sum of the two volumes after dividing each by its corresponding
target size. Break ties by breadth-first order. For each of the first
64 and first 256 choices, initialize the selected patterns with their
prefix counts, leave other entries zero and propagate to radius 12.
This tests the available path count at every target pattern.

The [distinct-prefix check](global_frontier_distinct.cpp) enumerates
normal scrambles through six turns once. From each selected intermediate
pattern work backwards through five turns, matching both the full
unnamed pattern and the normal move boundary. Allow shorter prefixes
on the first side only when the second side is empty. Before eliminating
duplicates, the resulting path count must match the independent
recurrence for every representative. Choose the unique pure relabelling
that makes the first edge carry label 24, then sort the complete
60-site positions. Two equal normalized positions have the same set of
possible suffix results. The recount grants every distinct prefix
every suffix, including turns that would cancel at the boundary.
Thus even this revised test is optimistic.

## Results

Every target pattern passed the raw volume test for both subsets.
The first-pattern example shows why that is misleading. At rank
9,471 the join recovers 663,590 normal prefixes but only 30,377
distinct normalized positions. A control used a 5+6 split and
anchored the frame on the last edge instead of the first. Counts
agreed at selection indices 1, 64, 65, 128, 192 and 256.

| Selected orbits | Normal prefixes | Distinct prefixes | Target patterns below N after recount | Maximum possible global coverage |
|---:|---:|---:|---:|---:|
| 64 | 1,332,607,552 | 68,903,636 | 237,159,999 | 6.45% |
| 256 | 2,449,525,168 | 229,082,804 | 237,158,081 | 21.44% |

The last column is the number of distinct prefixes times W(12),
divided by the full puzzle size, rounded up. Neither of these plans
can cover the puzzle. These are caps on the particular constructions,
not distances for individual positions.

Even without selecting any intermediate patterns, the least populated
centre pair at radius 23, rank 221,079,353, has
207,367,142,254,105,224 normal paths from home, about 1,566 times N.
Its distance in this projection is nine. Counting normal paths in
this projection alone is too weak to prove a 24-turn lower bound.

## A constraint on every 11+12 choice

For an orbit let a be its maximum raw contribution to the global
count and b its contribution to the four distant pairs. The ranking
above sorts by a + 59,290,000 b, since 237,160,000 / 4 = 59,290,000.
Replacing the prefix count with its distinct count can only decrease
this score.

* The largest revised score among the 256 examined orbits is
  81,496,463,673,568,363,872.
* The largest possible revised score outside the first 256 is at most
  the last selected raw score, 323,117,371,772,282,179,920.
* A complete plan must supply at least twice the full puzzle size in
  combined score. The contributions to both constraints have to be
  large enough simultaneously.

Consequently **at least 195 intermediate centre-pattern orbits** are
necessary for any plan with these two budgets. Independently, one
normalized prefix position can supply at most 29,393,241,312,033
continuations. At least **1,068,549,503 distinct prefix positions**
are required, counting the spatial images. Neither minimum is a
sufficiency claim. The numbers of middle patterns and named families
are different quantities. This test makes no change to the count of
completed families. [Lean](../../lean/Fto/Lower/GlobalFrontierAdaptive.lean)
checks the mixed-score inequality given its numerical premises.

## Reproduction

The [summary](results/global-frontier-gates.json) can be recomputed
from the saved TSV files with `python3 -B global_frontier_gates.py`
in `lower/h200`. To rebuild all inputs, use the same little-endian
`model` file as [the earlier census](global-frontier.md#reproduction).

```sh
set -e
d=../../data/global/templates
for i in gates distinct; do
    c++ -O3 -march=native -pthread -std=c++17 global_frontier_${i}.cpp -o "$d/frontier_$i"
done
(
    cd "$d"
    ./frontier_gates > gates.tsv
    ./frontier_gates --probe > probe.tsv
    ./frontier_distinct < middle.tsv > distinct.tsv
    ./frontier_distinct --check < middle.tsv > alternate.tsv
    awk 'NR==1||NR==64||NR==65||NR==128||NR==192||NR==256' distinct.tsv | cmp - alternate.tsv
    ./frontier_gates --distinct > recount.tsv
)
for i in gates middle probe distinct recount; do
    cmp "$d/$i.tsv" "results/global-frontier-$i.tsv"
done
```
