# Balanced corner/palette checkpoint capacity

This is an obstruction to one specific two-phase architecture. It does not
bound unrestricted FTO distance. Require an intermediate state with all
corners and one complete named centre palette matching a projected goal.
Allow either checkerboard side and either split (11+12 or 12+11), with
shorter phases allowed. The capacity of the union is at most **2.891113%**
of fixed-frame legal colour states. The remaining ≥97.108887% cannot be
covered by these particular phase limits and checkpoint choices.

## Calculation

The fixed-frame census is
`11520 × (12!/2) × 369600² = 376897600550338560000000`.
It uses the existing native group census and its legal-product factorization.
The 576 goal-preserving paired symmetries have only two images of the
12-site palette set, one on each side. Thus allowing all those symmetries
costs at most a factor of two.

Reverse a solution at its checkpoint. From a full goal, follow a tail
scramble to a state whose corner/palette projection is any projected goal,
then follow a prefix scramble of length at most k. Adjacent turns of the
same face can be combined or cancelled using the order-three move law.
Consequently it suffices to count face-normal scrambles, with no adjacent
same-face turns. Normalization preserves the full action and never increases
length. It may shorten either phase independently.

Let A be the sum of the 16 move actions on projected states and B_i the sum
of the two turns of face i. Then B_i² = B_i + 2I. The operator N_d summing
face-normal scrambles of length d satisfies N_0=I, N_1=A,
N_2=A²−A−16I and N_d=N_(d−1)(A−I)−14N_(d−2) for d≥3.
This follows by subtracting continuations on the last face and using the
identity for B_i². The native program evaluates these operators on the
projected-goal indicator, using the verified 288-element side-preserving
quotient. Counts include multiplicity. Maxima over the 12 projected goals
are conservative for every full goal.

For prefix limit k and tail limit j, the number of covered full states is
at most 12 × sum_(d=0)^j max_goal N_d(goal, projected goals) ×
`[1 + 16(14^k−1)/13]`. Each tail and prefix spelling determines at most
one full state from a given full goal. Overcounting is harmless.
The bounds for (k,j)=(11,12) and (12,11) are respectively 0.552897% and
0.892661%. Add both and multiply by two for the two palettes. This union
also includes all shorter splits with both phase lengths at most 12 and
total length at most 23.

## Reproduction

From the repository root:

```sh
python3 -B lower/h200/global_checker_corner_palette.py --samples 0 --returns --output /tmp/projection.json
python3 -B lower/h200/global_checker_checkpoint_capacity.py /tmp/projection.json --check-shallow
```

The native run takes about 100 seconds on the test Mac. The second command
independently enumerates face-normal projected walks through depth four and
checks the recurrence results. Frozen native output and the resulting
capacity table are in `projection.json` and `capacity.json`.
The graph, group census, and numerical capacity are computational checks.
The generic finite-product capacity lemma is in
`lean/Fto/Lower/CheckpointCapacity.lean`; the concrete enumeration and
this capacity calculation have no complete Lean linkage.

This obstruction does not cover other checkpoints, longer or adaptive
phase budgets, multiple intermediate states, or unrestricted searches.

## Relaxing the checkpoint

The same count can allow the corner state to match a goal and at least
q of the 12 palette sites to match that same goal. It permits any choice
of matching sites. A forward quotient walk DP records the number of matching
sites at each endpoint. The score is invariant under the quotient symmetries,
and all projected goals lie in one orbit. The face-normal recurrence is
applied to the starting distribution. Independent direct enumeration through
depth four agrees, and q=12 matches the separate backward DP.

For either palette and either balanced split, the capacity bounds are

| Required matching sites | Upper bound on fraction |
| --- | --- |
| 12 or 11 | 2.891113% |
| 10 | 31.268800% |
| 9 | 94.480872% |
| 8 | 253.997570% (uninformative) |

These are upper bounds with multiplicity, so values above 100% do not imply
coverage. In particular the 9-of-12 relaxation still cannot cover all states
under these phase budgets. To reproduce, use `--profile` instead of
`--returns` in the first command. The resulting profile and derived table
are frozen in `profile.json` and `profile-capacity.json`.

## Variable split across the middle

With `--extended-returns`, the native DP counts through depth 23 using
128-bit integers. The total number of face-normal walks at depth 23 is
16 × 14²², which fits in 128 bits. The first 13 results agree with the
separate depth-12 run, and the direct depth-four check passes.

For a route whose two phases each take at most 16 turns and whose total
is at most 23, it suffices to take the union of the ten rectangles
`prefix ≤ k, tail ≤ 23−k` for k=7,…,16. Every permitted pair of
phase lengths lies in at least one rectangle. Summing the capacities
and allowing either palette gives **65.492335%** as an upper bound.
Thus even allowing the split to vary across this whole range cannot
cover every state with this checkpoint. Allowing phases up to 17
exceeds 100% under this bound and gives no exclusion.

```sh
python3 -B lower/h200/global_checker_corner_palette.py --samples 0 --extended-returns --output /tmp/extended.json
python3 -B lower/h200/global_checker_checkpoint_capacity.py /tmp/extended.json --check-shallow
```

Frozen output: `extended.json` and `extended-capacity.json`. The extended
run took about three minutes on the test Mac. The bound concerns an exact
corner/palette checkpoint and the two side choices, with unrestricted
scrambles in each phase. It does not exclude other checkpoint definitions.

## Stronger bound using opposite-face blocks

The preceding bounds normalize only same-face turns in the tail. A stronger
calculation also combines commuting opposite faces. The four opposite pairs
were checked against the full native move permutations. Within each pair,
the two order-three turns commute, so a maximal run on the pair has a
representative of cost 0, 1, or 2. Cancel empty runs and merge adjacent
equal-pair runs until neighboring nonempty blocks have different pairs.
This preserves the full action and never increases cost.

Let A sum the 16 moves and C sum the 16 products of turns on opposite
faces. With D=1+t−2t², the generating series of these block-normal
scrambles is

    F(t) = D² [4(1+t)² I − t(1+t)A + t²C − 3D² I]⁻¹.

To derive it, for each pair let B_i(t) be the sum of its nonidentity
blocks, weighted by turn cost. The inverse of I+B_i is the product of
the two single-face inverses. For one face with S=x+x⁻¹,
`(I+tS)⁻¹ = [(1+t)I−tS]/D`. The free-product block series satisfies
`F = [I−Σ_i B_i(I+B_i)⁻¹]⁻¹`. This counts formal block spellings,
even if further identities exist in FTO.

The native quotient DP evaluates the coefficients on the projected-goal
indicator. The direct Python enumeration checks all goal frames through
depth six, including the first nonzero return coefficient at depth six.
The prefix counts are checked independently by block combinatorics.
For d≥1 the number of formal block-normal spellings is
`Σ_b 16·12^(b−1)·choose(b,d−b)`, with ceil(d/2) ≤ b ≤ d.

With both phases ≤19 and total ≤23, the union over all splits and
either palette has capacity at most **30.777697%** of fixed-frame
legal states. With both phases ≤17 the bound is **18.590576%**.
These bounds count overlaps repeatedly, making them conservative.
They do not exclude unrestricted solving or other checkpoint definitions.

```sh
python3 -B lower/h200/global_checker_corner_palette.py --samples 0 --trace-returns --output /tmp/trace.json
python3 -B lower/h200/global_checker_checkpoint_capacity.py /tmp/trace.json --trace-prefix --check-shallow
```

The native run took about nine minutes on the test Mac. Frozen results
are in `trace-returns.json` and `trace-both-capacity.json`. The numerical
enumeration remains native-checked. The complete concrete calculation
has not been linked to a Lean theorem.

## Relaxed opposite-block checkpoint

The trace-normal DP can also score endpoints by how many sites of one
palette match the same goal as the exact corners. Its forward distribution
uses the same block recurrence as the backward return count. All projected
goals are in one checked symmetry orbit. Direct enumeration through depth
four agrees, and the 12-site column agrees with the separate backward
calculation through depth 19.

For either palette and any split with total ≤23, the following are upper
bounds on the covered fraction. Each row requires the exact corners and
at least the indicated number of matching sites of one palette.

| Matching sites | Both phases ≤12 | Both phases ≤14 | Both phases ≤16 |
| --- | --- | --- | --- |
| 8 | 40.6417% | 141.4924% | 310.8600% |
| 9 | 14.1885% | 55.2493% | 153.1783% |
| 10 | 4.7799% | 19.1249% | 55.6536% |
| 12 | 0.4340% | 2.1126% | 7.1541% |

Bounds above 100% are uninformative. The table counts repeated
representations and is not a measured coverage rate.

```sh
python3 -B lower/h200/global_checker_corner_palette.py --samples 0 --trace-profile --output /tmp/profile.json
python3 -B lower/h200/global_checker_checkpoint_capacity.py /tmp/profile.json --trace-prefix --check-shallow
```

The frozen input and derived output are `trace-profile.json` and
`trace-profile-capacity.json`.

## Disjoint prefix partition and shortlex rules

An improved bound partitions by the exact length p of the normalized
prefix. If both phases have length at most K, the normalized tail has
length at most min(K,23−p). For each of the 12 full goals and two
palettes, sum the number of prefix spellings of length p times the
corresponding cumulative projected tail count. This avoids counting a
prefix separately for every admissible split rectangle.

The optional shortlex prefix mode additionally uses 24,540 verified
action-preserving rewrite rules. The frozen corpus is
`rules-depth6.txt`, SHA256
`79ed581a69e68abc3595b6cde9502b5affc3dbf7841a4d0723868c2fefbf7899`,
from the independent checkpoint audit. Each rule is checked on all 60
sites and strictly decreases length or face-ordered lexicographic rank.
Adjacent same-face reduction and ordered commuting swaps decrease the
same rank. Thus repeated rewriting terminates with a prefix in the
counted language, without increasing length. An automaton counts this
language by exact length. The 24 length counts match the independent
native census.

| Matching sites | Phase cap K | Capacity upper bound |
| --- | --- | --- |
| 9 | 14 | 49.611793% |
| 10 | 16 | 49.450551% |
| 12 | 19 | 27.034290% |

```sh
python3 -B lower/h200/global_checker_checkpoint_capacity.py \
  lower/h200/results/checkpoint-capacity-v1/trace-profile.json \
  --shortlex-prefix --partition-summary --check-shallow
```

See `shortlex-partition-summary.json` for the full summary. The
opposite-block normalization, action preservation, nonincreasing cost,
and clean block structure are kernel-checked in
`lean/Fto/Lower/OppositeBlocks.lean`. The shortlex rule verification,
automaton counts, projected DP and full-state population remain
separate native computations without complete Lean linkage.
