# Counting distinct positions with two checkerboard ends

Allowing [either checkerboard to finish](global-checker-cross.md)
raises the coverage guarantee to 114,911,991,775,384,094,950 distinct
positions. The one-direction count below is the input to that result.

A single middle scramble can stand for billions of FTO positions. To
count those positions we have to detect overlaps between different
middles. The [earlier method](six_axis_volume.md) compared pairs of
middles and subtracted possible conflicts. The [new counter](global_checker_cells.cpp)
marks the outputs of each middle directly. It does this on a much
smaller set than the physical positions.

## What one middle represents

Use the same frame and two checkerboards A and B as in the earlier
calculation. Starting at solved, turn only A faces, play a middle
scramble M, then turn only B faces. The sum of the three lengths must
be at most 23. The inverse sequence gives a solution at that cost.

Each outer subgroup splits into 81 rotations of edge triples and
11,520 corner actions. Write T and V for the accompanying actions of
the B and A corner groups on the opposite centres. First group the
middles by their aligned edge permutations. We use only groups with a
unique aligning choice of left and right edge rotations and final
frame. Simultaneous rotations let us process one representative and
multiply by the number of distinct edge groups it represents.

The aligned A colours, after removing the visible corner action, and
the aligned B colours form a pair called the key. As derived in the
[edge alignment argument](six_axis_volume.md#aligning-the-edges-without-conflating-positions),
its value for one middle and one first corner action c is

    (u T(c)⁻¹, S V(c) v).

Here S is the solved B row. The A row u and B permutation v are
determined by the aligned middle. Different keys certify disjoint
sets of positions within an edge group. For one fixed middle and c,
the edges recover the two trit settings and final frame, then the
visible corners recover the remaining corner action. This makes all
allowed choices for that particular key occurrence distinct.

## Compute the union in small pieces

Group the A rows u by their orbit under T. Write u = w T(h) for the
representative w, put c = z h, and put p = V(h) v. The key becomes

    (w T(z)⁻¹, S V(z) p).

Let J stabilize w. The first row agrees for exactly the choices z s,
where s is in J. For that one first row, the entire set of possible
second rows is obtained by evaluating

    S V(z) V(s) p

for the available p and all s in J. Replacing p by V(s) p only
permutes the tests, so keep one such p at its earliest length. Mark
an output only the first time it occurs. A hit at length d is a key
with at least one representation at that length.

Two reductions make the calculation small.

* The 11,520 rows S V(z) split into 960 sets of twelve under even
  colour relabellings. Relabelling every output preserves equality
  and the length of its first appearance. Process one row per set.
* On those 960 sets, J acts by permuting sites. If the orbit of a
  set has size r, the orbit represents 12r choices of z. Each fixed
  first row has exactly |J| choices, so the multiplicity of the
  resulting count is 12r/|J|. The program checks integrality and
  the total multiplicity for each A orbit.

The marks use exact indices in [0, 369600). Split a B row into two
halves of six sites. The first half determines the counts of each
colour left for the second. Store the starting index for each first
half and the rank of the second half within its multiplicity class.
All 369,600 balanced rows must get different indices. The vectorized
version uses byte shuffles and two bit planes. The scalar version
performs the same permutation on an array of twelve digits.

## Convert keys into positions

For a middle of length d and a fixed c, let W(c,d) count choices
of both trit settings and the last corner action that fit the budget.
This is the convolution of the first subgroup's distance histogram
at c with the full second histogram, summed through 23−d.

If n middles supply k new keys at this length, select one occurrence
per new key. The full list of available weights has n copies of
every W(c,d), even though the keys themselves can repeat. Taking the
k smallest weights therefore gives a conservative lower bound. This
does not require the weight to be constant on a colour orbit.

An independent calculation reconstructs the histogram from site
permutations. For a threshold t the selected weight is at least

    k t − n Σ_c max(0, t − W(c,d)).

Choosing the weight at the crossing of k in the sorted list gives
the same answer as taking the k smallest weights. The bound uses the
deficit of every occurrence below t, even an unselected one.

## What the calculation covers

All counts below are for ordinary FTO, with like-coloured centres
interchangeable and the 12 solved frames identified. Each entry in the
right column is a **lower bound on distinct positions with a solution
of length at most 23**. Depth here measures the middle segment.

| Middle length | New keys | Cumulative positions |
|---:|---:|---:|
| 0 | 11,520 | 870,712,934,400 |
| 1 | 0 | 870,712,934,400 |
| 2 | 552,960 | 42,664,933,736,448 |
| 3 | 6,587,136 | 540,538,498,461,696 |
| 4 | 80,352,720 | 6,613,696,395,500,172 |
| 5 | 974,880,960 | 80,223,232,364,945,268 |
| 6 | 12,224,761,632 | 970,892,421,311,444,460 |
| 7 | 155,946,789,108 | 10,139,507,209,280,248,265 |
| 8 | 1,954,697,907,648 | 73,272,526,161,840,415,181 |

The final row accounts for at least **0.23329156%** of the
31,408,133,379,194,880,000,000 positions. At most
31,334,860,853,033,039,584,819 lie outside that guarantee. The
[recorded calculation](results/global-checker-eight.json) is about
7.31 times the earlier seven-turn bound. The improvement at equal
depth seven is about 1.17%. Most of the gain comes from handling a
longer middle.

The faster enumeration uses simultaneous rotations to keep a least
first pair of turns. It expands **every** rotation taking the resulting
edge class to the chosen representative. Ties matter. It omits a
double block of opposite turns at either outer boundary, where one
turn could instead join the neighbouring subgroup. Completeness of
this enumeration is unnecessary for a lower bound on coverage.
Both enumerations gave byte-identical output through eight.

On a single low-priority Ryzen 7 3700X thread, the two eight-turn
enumerations took 163.2 and 95.5 seconds. They made 17,692,266,528
second-row lookups over 17,754 groups and identified 2,123,931,843,684
keys after symmetry expansion. At seven turns, the corresponding runs
took 18.0 and 12.1 seconds. The previous combined position and body
counter took 75.0 seconds on that machine. The new counter omits
the separate body calculation, so the latter timing compares
different outputs.

## Complete blocks and a way to recover their solutions

Call two positions part of the same B block if they differ by turns
of B and a final free rotation. The rotations normalize the B subgroup,
so this is an equivalence relation. For every start the 972 choices
of B edge trits and frame have distinct effects on the edges. Once
these are fixed, the 11,520 B corner actions give distinct visible
corners. Thus every block contains 933,120 positions modulo frames.

An identifier independent of the start within a block is obtained
by minimizing the edge row over the 972 choices and restoring the
corners to solved using the unique B corner factor. The remaining
36 bytes suffice. The normalization is unique and reversible using
B and frame actions. This partitions the full space into
246,400 × 369,600² = **33,659,265,024,000,000** blocks, including
the edge groups skipped by the two-ended count.

For each first appearance of a key choose one producing middle M and
first corner action c. Each of its 81 left trit choices determines
one whole B block. These blocks are disjoint. A shared position would
force the key to agree, and the unique edge alignment for the chosen
middle would force the same left trits. This argument uses all right
actions before imposing the budget.

Now replace the weight W(c,d) by the number of left trits for which
the A cost is at most 23−d−r. Each such prefix reaches a block with
at least r turns to spare. Apply the same lower-bound calculation.
The B distance histogram gives the following
[separate guarantees](results/global-checker-blocks.json).

| Entry cost at most | B turns left | Blocks at least | Possible gaps per block at most |
|---:|---:|---:|---:|
| 12 | 11 | 503,268,230,311 | 0 |
| 13 | 10 | 3,032,548,172,985 | 32 |
| 14 | 9 | 15,070,388,087,381 | 2,489 |
| 15 | 8 | 58,833,873,693,897 | 168,765 |

These guarantees overlap. The first row alone gives
469,609,651,067,800,320 solved positions. All of those positions are
already within the construction used for the position bound.
They do not automatically close a named family, which fixes edges
and centres and varies only the corners. The [named family census](results/global-frontier-snapshot.json)
remains at 11,884 of 56,800,010,473,823,856. No new family credit
comes from this calculation.

The [decoder](global_checker_route.py) accepts a target and a proposed
middle scramble. Match the 81 left trits with the 972 inverse right
alignments using edges. For every match undo the middle on the aligned
B colours. They identify c uniquely if a match exists. The visible
corners now fix the other corner action. Recover both shortest outer
paths by following breadth-first search predecessors. Check all the
remaining colours, then conjugate the reversed scramble by the final
frame. Every returned solution is replayed in both the 60-site and
72-sticker models. A miss says nothing about other middles. The
aggregate counter discards paths, so this decoder still requires a
candidate middle as input.

## How many entries would a complete cover require?

Fix B as the final face class for the whole calculation. An entry is
a prefix from solved, followed by all B finishes within the remaining
budget. We allow arbitrary prefixes and count every distinct entry
in its destination block. The following restriction is on that form
of proof. It allows many entries to be produced by a single computation.

First put each prefix in normal form. Combine adjacent turns on the
same face, commute opposite faces, and group turns into axis blocks.
If the last axis block contains a B turn, slide it to the end and
absorb it into the finish. The shorter prefix has enough extra budget
to preserve every position formerly covered. Repeat and merge
identical prefixes. Every nonempty remaining prefix ends with a
single A turn.

There are 8 such one-turn prefixes and 96 of length two. Prepending
a block gives three choices of a different axis, and four settings
each for a single or double block. Thus for n ≥ 3 the number at
length n is bounded by 12 times the sum at n−1 and n−2. Including
the empty prefix, the cumulative capacities P are

| Length | P |
|---:|---:|
| 12 | 13,641,450,767,049 |
| 13 | 176,359,447,872,201 |
| 14 | 2,280,010,783,670,985 |
| 15 | 29,476,442,778,518,217 |

For one entry per block let H(r) be the exact B distance histogram
and N the total block count. At most min(N, P(23−r)) entries can
use layer r. Summing those quantities times H(r) gives at most
24,097,464,286,355,147,412,624 positions, **76.73%** rounded up.

### Two and three entries

Normalize the first entry to identity by left translation within B.
Write y and z for the inverses of other entry points. Testing a target
x against the three entries now uses the subgroup lengths of x, yx,
and zx. This is valid in any block because its 933,120 labelled
actions give distinct positions modulo frames.

For two radii a and b let F(a) denote the subgroup elements farther
than a from identity. The failed shifts are exactly F(b) F(a)⁻¹.
One can either enumerate this product or remove y as soon as some
x in F(a) has yx in F(b). The [pair test](global_checker_pairs.cpp)
uses the product for two sparse complements. Both methods returned
[the same counts](results/global-checker-pairs.txt), in 3.1 versus
39.8 seconds before adding a common transition audit. A separate
Python check multiplied full 60-site permutations for the five
pairs starting at radius 9 or 10 with second radius at least 8.
All five matched. It took 106 points outside radius nine to rule out
every radius-eight partner in this ordering.

| Radii | Relative placements covering the block |
|---|---:|
| 8 and 8 | 0 |
| 9 and 8 | 0 |
| 9 and 9 | 63,732 |
| 10 and 7 | 0 |
| 10 and 8 | 6,900 |
| 10 and 9 | 879,516 |
| 10 and 10 | 932,975 |

An elementary obstruction already rules out 8, 7, 7. For one
fixed corner action, radius eight misses all 81 trit settings.
Any radius-seven ball hits at most 37 settings at any given
corner action. Two together can supply at most 74.

The [triple test](global_checker_three.cpp) rules out even **8, 8, 8**.
Conjugating by any of the 12 frame rotations preserves length.
Swapping the first two entries and translating back to identity
replaces y by its inverse. These operations leave 39,464 representatives
for y. For every representative we retain **all 933,120** choices
for z. Swapping the first two changes z as well, so independently
canonicalizing the third would be unsafe.

For each of 768 test points x in F(8), store the bits for which zx
is also in F(8). For a given y take the union of these masks only
when yx is in F(8). Each set bit supplies a specific missed point.
For any clear bit, scan F(8) directly until a common miss is found.
The [first run](results/global-checker-three.txt) needed 18 direct
checks and the [second](results/global-checker-three-check.txt)
needed 23. Both excluded all 36,824,647,680 representative pairs.
The order of test points affects runtime only. Every rejection requires
a witness.

### Counting the necessary entries

A block with one entry needs a prefix through 12 because the B diameter
is 11. With two entries, either one prefix is through 13 or both are
through 14, by the failed 9 and 8 test. With three, at least one must
be through 14, by the triple test. If k entries cover a block and
a, b, c count its entries through 12, 13, 14 respectively, then

    k + a + b + c ≥ 4.

Hence **31,379,254,240,329,015 blocks** (at least 93.22%) need four
or more entries. Summing the inequality gives at least

    4N − P(12) − P(13) − P(14) = 132,167,048,413,689,765 entries.

A 720-hour plan would have to account for over 50.99 billion such
entries per second on average. This is a count of represented entries.
It gives no lower bound on GPU time when one calculation can certify
many entries. A proof that changes the final checkerboard from one
target to another need not satisfy this fixed-partition constraint.
No failed layout supplies a scramble requiring 24 moves.

### Choosing the better final face class

Allow either side at each target. Count one entry for each prefix
and assigned final class, even when the same piece of code certifies
many entries. For K entries, at most K can contribute to any one B
distance layer. At most twice the corresponding prefix capacity can
reach that layer, since either side is available and the histogram
is the same. This gives the upper count

    Σ_r H(r) min(K, 2 P(23−r)).

Even giving every entry the entire radius-eight ball, and every
eligible shorter prefix the extra layers, gives at most

    764,355 K + 2 [166,276 P(14) + 2,457 P(13) + 32 P(12)].

The first K passing the capacity test is **40,097,917,498,654,204**.
One fewer leaves a deficit of at least 175,365 positions even with
zero overlap. This is a necessary count of side-assigned entries.
For a one-billion-object proof using these finishes, each object
must represent more than 40 million entries on average. The next
question is how to certify large collections of entries jointly.

## Verification and reproduction

From `lower/h200` with a C++17 compiler and Python 3, run

```sh
python3 -B global_checker_test.py --full
python3 -B global_checker_test.py --products-only
python3 -B global_checker_cells.py
python3 -B global_checker_blocks.py
cd ../../lean
lake build Fto.Lower.GlobalCheckerCells Fto.Lower.GlobalCheckerBlocks
```

Add `--direct` to the first command to repeat the slower enumeration
through eight and the independent direct pair scan. The smaller
default test uses both scalar and optimized builds through four,
expands the original 11,520 corner actions on all 369 groups there,
and checks both recorded reports. The seven- and eight-turn tests
expand 18 and 12 selected groups, respectively. Every dense B index
is checked against all 369,600 colour rows. The subgroup tests check
all 7,464,960 generator transitions of B against 60-site permutations.
The decoder test uses 32 constructed cases in each of 12 orientations.
All 384 solutions replay in both models, including 336 of length 23.
These controls test consistency and carry no additional coverage credit.

[GlobalCheckerCells.lean](../../lean/Fto/Lower/GlobalCheckerCells.lean)
checks the change of coordinates, coset and relabelling arguments,
weight inequality, conditional disjointness and total.
[GlobalCheckerBlocks.lean](../../lean/Fto/Lower/GlobalCheckerBlocks.lean)
checks the 12+11 transfer, conditional whole-block count, complement
product, bit-mask implication, rotation and swap reduction, and the
entry-count argument. The puzzle census, exact subgroup tables,
native key unions, pair and triple results and applicability of the
normal-prefix count to the physical search remain outside the kernel.
This is a computational coverage result with a partial formalization.
