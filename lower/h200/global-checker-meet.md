# Sharing a 10 + 13 search across FTO families

Research note, 31 December 2026, Pacific time

Of the 5,206 [high-symmetry candidates with demand 14](global-checker-demand.md),
**135 have solutions in at most 23 turns in this experiment**. The other
5,071 remain candidates. Only 26 of 416,888 meeting groups were sampled.
Even a missing solution after this entire sample yields no new lower bound.

The same searches produced solutions for other corner arrangements in
the 310 families. After removing symmetry copies and overlap with the
[earlier explicit ledger](results/global-checker-panel-index.json), the
increase is **86,637 classes**, or **4,131,636 positions** counting
rotations once. The 135 are included. The largest number of corner rows
covered here in one family is 4,469 of 11,520. The count of complete
families remains 11,884 of 56,800,010,473,823,856.

## What can be shared?

Choose an edge arrangement up to symmetry as the meeting point.
From each candidate family, search up to 10 turns. From solved, search
up to 13. When the two routes agree on edges and centres in the same
frame, the routes determine which starting corners work. The existing
[shared search](family_wave_many.md) computes the solved side once for
many families. Here we also share the comparisons on the candidate side.

In the notation of that search, let T fix a family's edges and centres.
For a pair of frame choices g,h the comparison on the centres is

    Y = (c_g T A_h⁻¹) U (p_h⁻¹ p_g).

Here Y is a solved-side endpoint, U is a candidate-side map on the
canonical source edge, c acts on labels and p on sites. A includes
the adjustment for the starting frame. The two parenthesized terms
give a list of 24 colour digits and a list of 24 source slots. Two
calls with the same source edge and both lists equal give the same
test for **every** U, including any continuation. Keep one comparison
and attach the list of callers to it. On a match restore each caller's
own corner action. Dropping all but one caller could lose solutions.

The 48 bits of the comparison key undergo an invertible shuffle
using xor shifts and multiplication by odd numbers modulo 2⁴⁸.
The upper 12 bits select one of 4,096 bins. A 64-bit entry holds
the lower 36 bits and a 28-bit index into the corresponding path
stream. The code rejects overflow. Each bin retains every colliding
solved-side entry and compares all 36 bits. Only a match requires
recovering the path, reconstructing the corners and testing the full
60-site equation. The positive replay separately checks all 72 stickers.

[Lean rules](../../lean/Fto/Lower/GlobalCheckerMeetRules.lean) cover
sharing with arbitrary caller-specific reconstruction, the packed
comparison and the address calculation. The assumptions include
retaining a representative of every distinct signature. The C++
implementation and orbit enumeration are outside the Lean kernel.

## Two controls

In meeting group 248862 the two implementations recovered exactly
the same sets of starting positions, independently replayed in both
models. These are single-thread local CPU timings after common setup.
The indexed search through eight turns had 21,531,553 rows and took
about 15 seconds to build in the first runs. The prepared table can
serve further groups. The timing differences include the changed
memory layout as well as sharing.

| Input | Candidate rows before | After | Identical starts | Before | After |
|---|---:|---:|---:|---:|---:|
| 310 families with stabilizer order four | 124,539,916 | 31,134,979 | 6,239 | 4.91 s | 1.10 s |
| 56 ordinary control families | 28,318,566 | 28,318,566 | 2,057 | 3.07 s | 0.91 s |

In the first control, 2,216 shared matches restored all 8,864
caller-specific matches. In the second there were 2,996 matches
before and after. Neither timing includes final verification.
In a slower clean rerun the corresponding times were 11.13 and
4.32 seconds for the first control, 8.69 and 2.08 for the second.
The regenerated ledger agreed byte for byte after decompression.

## Selecting groups at a similar cost

For every meeting edge, count paths through the normal move recurrence
with three initial weights. L counts ten-turn paths from the 310
families, T counts ten-turn paths from all 5,206 candidates and R
counts thirteen-turn paths from solved. These are counts at exact
length, with repetitions. They estimate workload and say nothing
about whether the centres and corners will match.

Exclude the two pilot groups and retain meeting edges with trivial
stabilizer. Use L/4 + R/48 as a work estimate. The factors describe
the input and solved symmetries. We selected the twelve largest
integer scores ⌊TR/(12L+R)⌋ among groups with estimated work in
[45 million, 55 million) and R/48 at most 40 million. Pair each with
a different unused group within 0.1% of its estimated work, using
a deterministic hash for control selection. Actual counts differ
from this proxy because the search uses shorter paths, normalized
eight-turn prefixes and continuations.

| Selection | Groups | Actual rows on both sides | Distinct candidates solved | Search time |
|---|---:|---:|---:|---:|
| Exploratory pilots | 2 | 97,514,106 | 6 | 2.52 s |
| Selected | 12 | 885,023,531 | 74 | 18.39 s |
| Matched controls | 12 | 882,129,083 | 58 | 20.45 s |

The selected group solved more candidates in ten of twelve pairs.
The arms overlap. Their union with the pilots has 135 candidates.
The comparison is exploratory and restricted to this input. Building
the scores cost about 10.5 s in the first run. The study supplies
neither a global speed estimate nor a reason to extrapolate GPU costs.
On the clean rerun the selected groups took 33.61 s against 32.06 s
for controls. The improvement in answers per row persisted, while
the timing order reversed.

| Required turns on the two classes, with the other free | Before | Solved here | Remaining |
|---|---:|---:|---:|
| 6 and 8 | 3,327 | 88 | 3,239 |
| 7 and 7 | 1,879 | 47 | 1,832 |
| Total | 5,206 | 135 | 5,071 |

The retained solutions have lengths 20 (2), 21 (3), 22 (8) and
23 (122). These are upper bounds for the individual positions.
No inference about their optimal distances is justified.

## Removing overlap

The 26 groups returned 365,582 rows and 344,303 distinct starting
positions in the canonical family frames. Fixing the body leaves
four symmetries. Minimizing the corners under just these four gives
one representative per class. If a corner has k distinct images its
full stabilizer has size h = 4/k. The class accounts for 48/h positions
modulo the twelve free rotations. As a check, the search actually
returned every one of the k images for every retained representative.

| Stabilizer order | New classes | Positions per class | New positions |
|---|---:|---:|---:|
| 1 | 85,598 | 48 | 4,108,704 |
| 2 | 872 | 24 | 20,928 |
| 4 | 167 | 12 | 2,004 |
| Total | 86,637 | | 4,131,636 |

None of the 310 bodies occurs in the 11,884 completed families.
The five additional sources in the panel index have no class in
common with this ledger. The explicit union is now 121,325,194
classes or 5,819,300,104 positions. Among the 3,186,388 classes of
order at least four, 3,148,354 lie outside this union. The other 32
new order-four classes beyond the 135 were incidental discoveries
outside the demand-14 queue. The [much larger aggregate guarantee](global-checker-arrivals.md)
may overlap. We do not add it.

There is a simple limit to symmetry sharing across all families.
If b is the number of images of a family modulo rotations then b ≤ 48
and b ≤ 24 for a nontrivial stabilizer. Summing 48 − b over all
families gives exactly 35,799,545,088 because the sum of b times
11,520 is the full position count. Hence at most 1,491,647,712
families have any nontrivial stabilizer. The [native census](results/symmetry-census.json)
gives 1,490,906,482, including 222,042 with order at least four.
These counts limit how often family symmetry is available. They
do not limit savings from different algorithms or predict elapsed time.

## A global test before searching a proposed list

Suppose every position must have a scramble with a first part of at
most thirteen turns from solved, a meeting edge drawn from **one fixed
list** and a second part of at most ten turns. The list may consist of
any edge orbits. This proposal needs at least **29** of them. Twenty-nine
is a necessary condition only. Varying the split or using additional
routes changes the problem.

The calculation deliberately grants every pair of paths a distinct
result. Even under this assumption the 26 sampled groups can cover at
most 16.38% of the full position space. Taking the 26 groups with the
most prefixes instead gives 2.47 times the entire space in path pairs.
Yet 26 ending edge orbits are short of paths. The deficits force
**120,997,487,911 or more families** to need another route for this
particular list. The following argument tests every list at once.

For edge orbit i write hᵢ for its stabilizer order and Pᵢ for the
number of normal scrambles of length at most thirteen reaching it from
solved. Let Rᵢⱼ count normal paths of length at most ten from one fixed
member of i into orbit j. Within each half, combine consecutive turns
of one face and put opposite turns in fixed order. This leaves the
meeting point intact. Count even pairs that could simplify across it.

Every edge within an orbit has the same counts because a symmetry
renames turns. If renaming changes the order of two commuting turns,
restore their order inside their opposite pair. Reversal and inversion
give a bijection with the corresponding paths in reverse. Since orbit
i contains 576/hᵢ oriented edge rows, we have

    hⱼ Rᵢⱼ = hᵢ Rⱼᵢ.

Choose nonnegative integers xⱼ and assign each ending position in j
weight hⱼ xⱼ. There are 48/hⱼ edge rows modulo free frames in j, with
369,600² × 11,520 positions each. The total weight required and the
most that one meeting group could deliver are therefore

    demand = 48 × 369,600² × 11,520 × Σⱼ xⱼ
    capacity(i) = Pᵢ hᵢ Σⱼ xⱼ Rⱼᵢ.

One reverse count gives all 416,888 capacities. Sort them and sum the
largest k. A shortfall rules out **every** list of at most k groups.

The last row of the [arithmetic trace](results/global-checker-demand-capacity.txt)
lists the nonzero weights as edge ID times multiplicity. Their sum is
122. Each physical position has weight at most 150. A named family
can therefore cover at most 150 × 48 × 11,520 units of deficit even
if every corner and every symmetry image contributes.

| Groups allowed | Largest total capacity | Families needing another route, at least |
|---:|---:|---:|
| 26 | 8,597,103,968,541,255,216 | 7,455,218,723 |
| 28 | 9,149,451,072,969,048,144 | 795,941,326 |
| 29 | 9,423,808,823,469,104,784 | 0 by this test |

Demand is 9,215,469,630,259,200,000. Uniform weighting only required
nine groups. To find stronger weights we initialized one unit at
each of the 26 weakest ending orbits for the largest-prefix list.
At each round choose the smallest number of highest-capacity groups
reaching demand, accumulate their delivery per ending orbit relative
to its population, then add one unit on each of the four weakest
cumulative orbits. After 24 rounds we froze the weights. The validity
of the test is independent of how we found them.

The [first computation](global_checker_demand_capacity.cpp) uses the
[normal path recurrence](global-frontier-gates.md#count-paths-in-both-directions)
on edge orbits. The [second](global_checker_demand_rank.cpp) records
the last axis and allowed opposite continuations. It obtains the same
bound with the frozen weights alone. Lean proves the threshold
inequality and conditional deficit arithmetic. For any t, the sum of
any k capacities is at most k t plus the sum over all groups of the
positive parts of capacity minus t. The independent checker evaluates
those two excess sums used by Lean. The path counts remain native.

## Reproduction and proof boundary

From `lower/h200`, the first command checks the [135 requested solutions](results/global-checker-demand-meet.tsv)
and the exact source of their [Lean proof](../../lean/Fto/Lower/GlobalCheckerMeet.lean).
The four columns are zero-based queue row, native state, solution in
native hexadecimal moves and meeting-group ID. The second command
checks the [compressed ledger · local file](../../docs/research/local-data.tsv#L328)
of canonical state and solution pairs, recomputes the overlap and emits
eleven Lean files into a fresh directory. The [Lean run](results/global-checker-demand-meet-lean.txt)
records the source hashes and the axioms used by each batch theorem.
Ten batches cover 8,192 rows each and the last covers 4,717.
The [report](results/global-checker-demand-meet.json)
records the SHA256 of the uncompressed data, the symmetry counts and
per-group receipt hashes.

```sh
python3 -B global_checker_demand_meet.py
python3 -B global_checker_demand_meet.py --ledger --emit data/meet-lean
cd ../../lean
lake build Fto.Lower.GlobalCheckerMeet Fto.Lower.GlobalCheckerMeetRules
for f in ../lower/h200/data/meet-lean/Part*.lean; do
  lake env lean -j1 --stdin < "$f" || exit 1
done
```

To reproduce the search, first regenerate the [queue](global-checker-demand.md#verification-and-reproduction).
Use fresh paths for the work directory and remaining queue. The remaining
file retains the original four columns in the original order. It has
SHA256 `e2b7957959a9371b0cf430b5844b203ec746809eb4bda226d3d77b744e99ce5b`.

```sh
python3 -B global_checker_demand_meet.py --queue data/demand-test/queue.tsv \
  --run data/meet-test --all-rows --remaining data/meet-open.tsv
python3 -B global_checker_demand_capacity.py data/meet-test --trace
```

Replace `--run` with `--audit` to reuse those outputs. Omit `--trace`
to check only the final weights with the independent recurrence.
The replay of the represented positions is unconditional in the Lean puzzle model.
Matching the inputs to that model, counting orbits, checking prior
overlap and establishing coverage of the sample are native checks.
This result changes neither bound on God's number.
