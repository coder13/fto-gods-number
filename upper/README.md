# A computer-assisted upper bound of 32

[32-turn report](FTO-32.md) · [31-turn work](LONG31.md) · [23-turn constructions](construct23/README.md) · [B03 classification](construct23/B03Classification.md) · [All experiments](../docs/research/catalogue.md)

The [proof by cases](STATUS.md) combines the published
[23-turn trapezoid result](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0)
with [all 766 rank-ten blocks](results/run32/summary.txt) and the
[checked exceptional join](../lean/Fto/Classifier32.lean).
The [final Lean theorem](../lean/Fto/Run32.lean) records the external
premises. The exact diameter remains open. For the final numbers, use
[the completed run](results/run32/reconcile-final.log) and
[reproduction guide](REPRODUCE.md#checking-the-final-32-turn-result).
The sections below document the development of the argument. Earlier
checkpoints and alternate sufficient tests retain their original scope.

We use regular FTO, 16 directed outer face turns, indistinguishable centres
of each colour and free whole-puzzle rotations. Physical names follow
[Omelettehedron](https://github.com/ArhanChaudhary/omelettehedron/tree/199a29026d4630cc1fa867d7e6246ef08ff68825).
The native engine numbers faces and turn directions differently.
[convert.py](convert.py) translates both positions and words before replay.
This directory contains new code. The solver is a pinned Cargo dependency.

## The reduction

A checkerboard of the faces gives two ways to apply Chen Shuang's trapezoid
split. For one side, AE records its centre colours and the edge arrangement
modulo independent cyclic relabelling of the three edges of each of four
colours. There are 369,600 × 2,956,800 projections. The symmetry index uses
4,127,692,800 slots. Counts of projections weight a slot by its centre-class
size. The 27 terminal slots account for 5,520 projections. Each projection
represents 81 × 960 × 369,600 = 28,740,096,000 positions in the fixed-corner
description. The classes have unequal size.

The reported 33 proof supplies the 23-turn finish for the full target.
A state with either side at distance at most nine therefore fits in 32.
For a side at distance ten, record every possible goal of a shortest route.
For a side at eleven, use the empty mask. For a pair of sides both at least
ten, a sufficient choice of labels intersects the union of the masks.
The empty union requires a direct solution.

| Rule | Labels | Weight / 5,520 | Direct cases | Positions in selected finish set per side |
| --- | ---: | ---: | ---: | ---: |
| Cover each depth-ten projection separately | 16 | 3,216 | 138,240 | 92,428,148,736,000 |
| Minimum weight with both sides | 12 | 2,448 | 138,240 | 70,355,755,008,000 |
| Smaller finish set, extra direct cases | 10 | 1,788 | 4,780,800 | 51,387,291,648,000 |

The last column is the size of a sufficient finish set, with equivalent
frames counted once. It is not a count of proven hard positions or a
runtime estimate. The minimum-cardinality joint choice uses 11 labels of
weight 2,688. The minimum-weight choice uses labels
`2 5 8 11 12 14 15 17 18 19 23 24`. The extended choice uses
`8 11 12 14 15 16 18 20 23 26`. These indices are [zero based](results/targets.txt).

### What we computed

1. [cover.rs](cover.rs) exports transitions and CPU depths zero to five.
   [cover.cu](cover.cu) completes the BFS, then propagates terminal bits in
   four sweeps. At depth d the bits are the union over adjacent slots of
   depth d−1. Each of the 12 weighted layer counts is checked. The CUDA run
   took about 94 seconds on an RTX 3050, excluding table generation.
2. [analyze.cpp](analyze.cpp) and [hitting.cpp](hitting.cpp) aggregate
   25,085,166 depth-ten slots, representing 6,617,546,556 projections. They
   evaluate all subsets of the 26 reachable labels using subset sums.
3. [joint.rs](joint.rs) verifies 25,359 masks by recursive CPU descent,
   including every mask with at most four bits. It groups edge cosets into
   10,568 orbits. For a fixed edge coset each possible mask has the same
   multiplicity across its orbit, by the 288 matched colour and position
   symmetries. Each representative has 81 edge arrangements. Exchanging
   checkerboards maps those arrangements into orbits for side B. The
   multiset is independent of the representative, since the exchange
   conjugates the symmetry group into itself. For each arrangement the
   centre choices on the two sides are independent, and there are 960
   fixed-corner choices. The resulting count at depths ≥10 on both sides is
   1,155,720,372,584,474,880 including 138,240 at (11,11).
4. [optimize.cpp](optimize.cpp) starts with small joint constraints. When
   a proposed selection fails on the full data, it adds counterexamples
   and repeats. It checks the final selections against every orbit.
   [Optimal.lean](../lean/Fto/Optimal.lean) proves both minima for the
   55 retained constraints. Identifying the constraints with the physical
   problem depends on the external enumeration.
5. [exceptions.rs](exceptions.rs) constructs the original 144 non-corner
   configurations and all 960 corner choices. It solves representatives,
   conjugates their solutions and replays them on all 138,240 sticker states.
   [The Lean certificates](../lean/Fto/Proofs) check 2,928 words of length
   18 to 26. The [symmetry theorem](../lean/Fto/Orbit.lean) extends them to
   their entire generated orbit. An external comparison matches 1,658,880
   spatial states, exactly 138,240 in the canonical frame.
6. The extended filter has 4,980 non-corner configurations in 100,540
   full-state orbits. [solve_list.rs](solve_list.rs) caches one solution per
   representative and verifies it. Any setup move on a retry counts toward
   32. All 100,540 have now passed [native replay](results/extended-replay.log)
   and [Lean verification](../lean/Fto/Extended.lean).

### Counting the unresolved positions

This separate conditional estimate does not assume that selected labels
have 22-move solutions. Let H be the number of target positions that need
more than 22 moves. The [published radius-one
distribution](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0)
and the certificate lengths in §6 imply
H ≤ 307,366,026,849 + 56,604,290 = 307,422,631,139. Every restricted path
of length 22 works on the actual puzzle. Among the depth-24 and depth-25
targets, only the 56,604,290 positions given words of length 23 can still
require more than 22. The [two worked examples](deepest.py) translate to
[Lean replays](../lean/Fto/Deepest.lean) of length 22 and 21, including
the three-element canonical orbit at restricted depth 25. The second
example is outside T.

Consider the spatial model with all 12 frames, dividing totals by 12 at the
end. For each depth-ten projection x and reachable terminal label j, fix a
word with endpoint y in j. The word injects the completions of x needing
over 32 moves into the completions of y needing over 22. Average this
inequality over the 288 symmetries of the projected graph. Each transformed
word is again legal and gives an injection. This uses transitivity on each
projection orbit and does not require the full-state hard set to be invariant
under arbitrary relabellings. Multiplying the averages by 288 makes the loads
integral. Each label is one orbit, as checked by the seed equivalence test.

For any subset U, at most 1,201,443 times its weight in depth-ten projections
have their entire mask inside U. This is the exhaustive subset calculation
in `hitting.cpp`. At any threshold, projections whose average unresolved
load exceeds the threshold must have their entire mask among labels whose
average hard load exceeds it. Summing over thresholds gives the same
factor for total loads. [Counting.lean](../lean/Fto/Counting.lean) checks
this implication and the arithmetic. When the first side is at depth eleven,
a position outside 32 must be at depth ten on the other side. Depths up to
nine admit the reported 23-turn finish and (11,11) has direct solutions.
The [joint calculation](results/normalizer.log) counts 20,576,747,520 at
(11,10) in that order. The conditional number outside 32 is at most

    1,201,443 × H + 20,576,747,520 ≤ 369,350,788,800,281,097.

Thus at least 99.9988240% of ordinary positions fit in 32 under these inputs.
This is a worst-case counting bound. The outstanding count could be zero.
The layer and orbit inputs are computational, and their interpretation as
the physical puzzle is not formalized in Lean.

The [fractional calculation](MASS.md) keeps the ratio 6,617,546,556 / 5,508
until the final division and lowers the same conditional ceiling to
369,350,705,749,287,063. It only needs label and mask-size marginals.

See [reproduction steps](REPRODUCE.md) and [small run records](results/).

## Covering many positions from one solution

The four A faces generate a subgroup H with 933,120 actions. An anchor
is a position with a known short solution. Every A-only shift of an
11-turn anchor has a solution in 22. The [Lean theorems](../lean/README.md#subgroup-proof)
also handle longer anchors, including two 13-turn anchors separated by
a particular shift. The native displacement is `[0,10,9,0]` in the
repository's move table. A solution in TNoodle notation uses different
face names. Always translate before applying this criterion.

The full trapezoid target splits into 170,016,000 orbits of H. The
[12-turn experiment](results/anchors12.log) covers 37,472,956,107,468 target
positions using prefixes from solved and an A-only suffix. It leaves
55,480,686,236,688 of the minimum-weight selection unchecked, or
41,500,588,930,560 of the extended selection. Those figures describe a
particular family of paths. They cannot be subtracted from the published
radius-one tail, because both families can certify the same states.
See [the literature review](LITERATURE.md) for ways to extend this search.

## TNoodle cross-check

[blocks.py](blocks.py) implements the first reduction suggested by
[TNoodle's FtoCubie](https://github.com/thewca/tnoodle-lib/blob/86e2dd5b9cba84b6a74a61809cdd6dbbc4803b74/fto3phase/src/main/java/levigibson/fto3phase/FtoCubie.java).
For a single colour it tracks 220 centre triples times 440 cyclic edge
triples. A fixed target face has maximum distance nine. With any rotated
target on the matching checkerboard it drops to seven. The
[example](results/blocks.log) is obtained by reversing a solution and
replaying it from solved. All eight colours have distance seven in that
example. Therefore choosing the easiest colour does not reduce the worst
case below seven. This statement is about the first step only.

Run `python3 upper/blocks.py` for these checks. Compile the small subgroup
BFS with `c++ -O3 -std=c++17 -Inative/include upper/ha.cpp native/src/move.cpp -o data/ha`,
then run `data/ha`.

## Longer prefixes and orbit coverage

[anchors.rs](anchors.rs) starts from solved, strips terminal A runs and
records the positions reached at the last B move. It also includes the
empty word. Positions are indexed by the B colours relative to the corner
stickers and a ring configuration modulo four independent A turns.
[Coverage.lean](../lean/Fto/Coverage.lean) proves the native orbit test.
The Rust computation checks its own coordinates and folds the 460 ring
classes into 27 symmetry classes. The 27 ring classes and the 27 labels
for the first phase have different meanings. An orbit's 81 edge shifts
can belong to different labels.

The [13-turn census](results/anchors13.log) certifies by computation
68,295,961,973,774 of 158,645,329,920,000 target positions within 22 turns.
It covers 51,399,107 entire orbits and parts of 21,830,890 others. The
12-label plan has 41,896,145,945,716 positions left, and the 10-label plan
has 31,622,204,108,692 left. A [second traversal](results/anchors13-baseline.log)
without the A-block tree matched every per-label and per-orbit total.
The tree reduced the number of 13-turn leaves from 2,073,717,108 to
692,726,302. Both traversals stay within the radius-zero move domain.

[tailcheck.cpp](tailcheck.cpp) tests a possible shortcut for the 32
exceptional shifts of length 11. A five-plus-five meet-in-the-middle search
used all 16 turns and 12 final frames. [None fit in ten turns](results/tailcheck.log)
even when testing only the ordinary colours from solved. This rules out
shortening these particular shifts in isolation. A different anchor or
a reduction at a word boundary could still work.

## GPU intersection experiment

[long.cu](long.cu) follows the radius-zero A-block traversal. In single mode
it keeps one shortest anchor per normalized orbit, breaking ties by edge
offset. In multi mode it keeps the least (length, offset, corner) in each
of 96 slots per orbit. Each complete shift index is assigned deterministically
to a slot. Collisions discard witnesses. A surviving witness always retains
its exact index. For a corner row, [intersect.cuh](intersect.cuh) intersects
81-bit sets of shifts left uncovered by each retained anchor.

| Maximum prefix | Coverage of T with one anchor | Coverage of T with up to 96 | Left in ten labels with up to 96 |
| ---: | ---: | ---: | ---: |
| 12 | [37,472,573,516,576](results/single12.log) | [37,472,954,835,370](results/multi12.log) | 41,500,589,304,730 |
| 13 | [68,249,382,907,631](results/single13.log) | [68,295,803,705,790](results/multi13.log) | 31,622,256,008,945 |
| 14 | [100,713,764,795,036](results/single14.log) | [105,428,246,973,840](results/multi14.log) | 19,449,947,410,680 |
| 15 | [109,559,627,437,532](results/single15.log) | [126,564,318,476,205](results/multi15.log) | 12,129,159,032,153 |
| 16 | — | [138,326,399,345,688](results/multi16.log) | 7,981,643,887,461 |

The uncapped CPU traversal covers 1,272,098 more positions at depth 12
and 158,267,984 more at depth 13 than the 96-slot experiment. At depths
12 through 14 two different CPU/GPU split points produced the same final
totals. The 15-move computation checked 24 sampled orbits directly on CPU
using individual distances instead of bit intersections. These checks do
not certify every step of the GPU execution. The [Lean intersection
theorem](../lean/Fto/Multi.lean) applies to verified words and the kernel's
own coordinate tables. No CUDA output is assumed by that theorem.

The logs use depth 17 as the sentinel for an orbit with no anchor. The
aggregates above pertain only to the indicated word families. Even perfect
radius-zero coverage of the positions reachable in 22 under that restriction
would leave 2,095,971,260,950 targets outside the restricted 22-ball,
according to the [published layers](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0).
Improving the global bound requires additional paths or avoiding these
endpoints.

## Two limits on symmetry shortcuts

[move_symmetry.py](move_symmetry.py) checks the product orders of directed
moves on native sites. All 60 site columns can be distinguished using just
the solved colours and their 16 neighbours, so the orders also hold on
ordinary legal positions. Preserving the pair orders allows 96 move maps.
One triple cuts that to 48. The existing generators realize
[all 576 combinations](results/move_symmetry.log) of these maps and solved
frames. This constrains symmetries with a fixed permutation of move names.

[normalizer.py](normalizer.py) tests using some of the nine entrance
turns at the solved end, while retaining the 23-turn guarantee for T.
For this test each solved-end word maps every centre triple as a whole to
a centre triple. This ensures its action is independent of the permutation
of identical centres in the unknown 23-turn word. Even choosing the most
favourable opposite-side multiplicities, the
[union bound](results/normalizer.log) leaves at least
903,277,422,530,991,360 positions outside those entrances. Neither test
limits approaches that use the specific labelled action of a solution.

## First returns outside the original target

[excursions.rs](excursions.rs) builds the physical move graph on a projection
that keeps A-centre colours, edge colours and four parity bits. It generates
words that first return to the unrotated target in at most five moves, with
the usual adjacent-turn pruning. A separate lookup over all twelve frames
detects whether a word ever goes farther than one move from the full target.
For example 54,000 length-five words counted with their starting projections
cross that boundary. All 81 edge lifts of each return are replayed on the
exact centre and edge arrangements before use.

The CPU experiment permits at most one such excursion anywhere in a
prefix from solved. The radius-zero traversal is still included. These
are three searches at the same 12-turn prefix budget.

| Allowed paths | Positions in T covered within 22 | Left in the ten labels |
| --- | ---: | ---: |
| [Stay in T](results/anchors12.log) | 37,472,956,107,468 | 41,500,588,930,560 |
| [Permit a near excursion](results/near-12.log) | 43,953,171,976,128 | 39,563,686,572,072 |
| [Permit either type](results/away-12.log) | 48,107,424,484,428 | 38,283,827,951,184 |

The additional 4,154,252,508,300 positions in the last row could also
have solutions with longer prefixes that stay within radius one. They
are an improvement over the preceding row, with no claim that they are
new relative to the published search.

The [near](results/near-13.log) and [combined](results/away-13.log)
13-turn prefix runs cover 81,143,942,696,246 and 86,847,024,400,278 positions
respectively. Allowing the second kind of excursion gains 5,703,081,704,032
at that prefix budget. The combined run leaves 26,296,291,028,310 in the
ten selected labels. Its first pass reproduces the 12-turn results.

## Starts with few ten-turn choices

[multiplicity.cpp](multiplicity.cpp) counts each available label once per
checkerboard. For every reduced slot with at most twelve labels,
[routes.rs](routes.rs) checks the complete shortest-path mask and counts
distinct terminal signatures. The [run](results/routes.log) checked
6,142,844 words over 73,916 slots. A signature retains the corner action,
the permutation of the twelve distinguishable edges and the selected
centre colours. Dropping the other centre action can undercount choices.
The two sides count separately throughout.

| Number of certified outcomes | Fixed-corner starts |
| ---: | ---: |
| 0 | 138,240 |
| 4 | 414,720 |
| 8 | 898,560 |
| 12 | 1,382,400 |

All other starts with both sides at depth at least ten have at least 13
side-tagged choices. This is a computational statement. Several choices
can fail together. [Mass.lean](../lean/Fto/Mass.lean) explicitly charges
collisions rather than multiplying success rates.

The [ten-label exceptions](results/closure.log) and the
[few-choice list](results/thin-closure.log) overlap in the depth-(11,11)
cases. [extended_check.py](extended_check.py) independently projects the
representatives to native sites and tests all 576 generated transformations.
The [union](results/combined-closure.log) covers 7,788 non-corner bases times
960 corner choices, with no overlaps between representatives. This verifies
the orbit partition relative to the input lists. The identification of
these lists using the depth table is still external.

[transfer.rs](transfer.rs) tries every shortest entrance on the few-choice
bases. It accepts an endpoint only when the entire corresponding right
orbit was covered. At [depth 15](results/transfer15.log) this left 55,932
of the 2,695,680 positive-choice positions. At [depth 16](results/transfer16.log)
38,634 remained. These are skipped or partial orbits, so a remaining
position can still have a short solution. [fibres.rs](fibres.rs) checks
whether grouping B-colourings under the corner action would avoid this
test. None of the 1,782 groups were wholly covered at [depth 16](results/fibres16.log).

## Checked words for both lists

The [GPU search](witness.cu) returns full prefixes for specific requests.
[recover.rs](recover.rs) reconstructs the A-only suffix, changes frames and
checks the moves on all 72 stickers. Prefix depth 12 yielded words for
[143,864 representatives](results/recovery12.log) and depth 14 for
[154,014](results/recovery14.log) of the 154,326 with ten-turn entrances.
Separate direct searches and previously checked words completed both lists.
Cache insert counts depend on timing.

The [Lean proofs](../lean/Fto/Certified.lean) now cover every submitted word
and its symmetry images. The [standalone audit](check_words.py) reads the
committed bytes, replays the words and reconstructs the disjoint canonical
orbits. It found [157,254 distinct representatives](results/words.log)
spanning 7,476,480 fixed-corner positions. The maximum submitted length is
32. The group action and 48-way canonicalization are proved in Lean. The
distinct counts and the correspondence with the phase-one enumeration
are checked externally. The universal 22-turn finish is still open.

## Removing the corner comparison

Only 38 symmetry orbits occur among the 7,788 edge and centre assignments.
[The audit](results/bases.log) found 22 orbits only in the ten-label
exception set, 15 only in the few-choice set and one shared orbit.
The original words were conjugated into a common frame for each class.
[Lean](../lean/Fto/BaseCover.lean) checks a complete corner table and every
word on every row of those 38 bases. It now suffices to compare edges and
centres. The attribution of the classes to the phase-one filter is external.

## Allowing one excursion on the GPU

The 96-slot traversal permits one first return of length 3 through 5.
The [checks](check_census.py) compare shortest-orbit counts with the
uncapped CPU runs at depths 12 and 13, check the three residual totals
against those reference runs, and audit sampled orbits in the CUDA program.
The two extension modes use different witness sets. Their totals cannot
be added.

| Prefix cap | Near excursion only, left in ten labels | Either excursion, left in ten labels |
| ---: | ---: | ---: |
| 12 | [39,563,687,033,472](results/ret-1-12.log) | [38,283,828,449,917](results/ret-2-12.log) |
| 13 | [28,005,351,044,853](results/ret-1-13.log) | [26,296,355,382,197](results/ret-2-13.log) |
| 14 | [15,741,121,441,126](results/ret-1-14.log) | [14,115,958,479,416](results/ret-2-14.log) |
| 15 | [8,701,985,136,387](results/ret-1-15.log) | [7,326,542,374,031](results/ret-2-15.log) |
| 16 | — | [4,006,948,627,063](results/ret-2-16.log) |

At depth 16 this covers 47,380,343,020,937 of the 51,387,291,648,000
positions on the ten labels. Across all targets 116,445,707 right orbits
are full, 52,368,398 partial and 1,201,895 have no anchor in this search.
[Grouping by B colour classes](results/away-fibres16.log) still gives no
entirely covered class for a fixed ring type.

## Testing published hard examples

The four regular positions reported by [coldsun0630](https://www.speedsolving.com/threads/some-hard-positions-for-face-turning-octahedron-puzzle.95216/)
as requiring 23 moves fall [outside the target on both
checkerboards](results/known-labels.log) under the pinned solver's face
convention. This tests membership only. It neither confirms optimality
nor establishes that every target fits in 22.

## Optimality after the direct proofs

The [21 mask counts](results/removed.txt) are the unions of the two
shortest-route masks on the covered bases, weighted by the 960 corner
choices. [joint.rs](joint.rs) recomputes them by CPU descent. Subtracting
those counts before optimizing leaves [343 minimal constraints](results/remaining-core.txt)
in the search's reduced instance. Each retained constraint occurs for at
least one position outside the covered bases. The full pass then checks the
winning selections against all pairs.

[Residual.lean](../lean/Fto/Residual.lean) uses just 55 of these necessary
constraints. The ten-label set hits all 55 and has weight 1,788. The
kernel proves a lower bound of ten labels and a lower bound of 1,788 on
their total weight. Relating the constraints to actual starts still uses
the computational census. The result applies when the direct exceptions
are fixed, the same label set is used on both sides and only shortest
entrances are used. It does not constrain state-dependent choices of
individual terminal configurations inside a label.

## From single-side misses to checked bases

For the ten-label choice, there are 6,660 raw missing projections per
checkerboard. The first list reduces to 54 symmetry representatives. The
second is grouped by its exact cyclic edge key. [The data export](results/join-data.log)
found 71 matching rows among the 4,374 arrangements of the first list.
They use precisely the 23 relevant base classes.
[The independent audit](results/join-check.log) compares the table against
the original projection lists, including all 539,460 edge lifts on the B
side. The [kernel proof](../lean/Fto/Joined.lean) checks that **every**
match is covered, without using these counts. The outstanding search
comparison is now entirely on single-side projections.

## Native finish obligations

[Physical.key32](../lean/Fto/ColourKeys.lean) reduces the physical problem
to two hypotheses. The first is a pair of one-sided inclusions for the
entrance failures. The second is a family of finish problems. Both use
only native FTO positions. The [Lean guide](../lean/README.md#reduction-to-27-rings-and-balanced-opposite-centres)
explains the proof chain.

The [27 words](results/destinations.log) identify the target classes
without solver slot IDs in the theorem. For each, fix the A-centre colours
and choose one of the 81 exact edge arrangements. Conjugating by the
[stabilizers](results/stabilize.log) of these projections leaves 531
templates at cost 22 and 1,080 at cost 23. The kernel checks the maps and
counts. No minimality of this partition is needed.

[Regrouping by A shifts](results/ring_targets.log) lets these templates
share solutions. There are 27 ring types, each with at most
12! / (3!)⁴ = 369,600 choices for the remaining centres. Each of the
9,979,200 resulting keys has up to 933,120 shifts to cover. Exactly 531
type and edge-offset pairs use the 22-turn budget. The reduction includes
some redundant 23-turn demands at unused offsets. This is a sufficient
test. An uncovered key or a failure of the test alone cannot disprove 32.
These rings use native coordinates. The GPU traversal uses its own
representatives and still needs a verified link or native certificates.

## Extending the shortest-route check to 32 options

The [extended census](results/routes32.log) covers all 25,085,166 slots at
depth ten. It visited 1,306,339,487 shortest words, stopping each traversal
as soon as it found 33 distinct signatures. A signature ignores the other
centre set. Each side has its own tag. Equal physical endpoints reached
from opposite sides can therefore count twice. Small counts describe the
chosen signatures and may underestimate the available routes.

The first thirteen rows match the original exhaustive short-mask scan.
After removing both previously proved sets, 156,556,800 starts have at
most 32 signatures, the smallest count being 16. For the transfer test
we retained all starts including earlier direct proofs. The independent
join uses the cheaper side for the 81 exact edge lifts, since one side must
cost at most half the threshold. At 27 it gave the same 20,376 sorted base
rows as the full join.

| Maximum combined signatures | Fixed-corner starts | Left by the original depth 16 | Left with one excursion |
| ---: | ---: | ---: | ---: |
| [12](results/away-transfer16.log) | 2,833,920 | 38,634 | 12,996 |
| [27](results/deep27-transfer.log) | 19,560,960 | 39,906 | 13,398 |
| [32](results/deep32-transfer.log) | 159,805,440 | 39,972 | 13,410 |

All three rows include 138,240 starts at (11,11) handled by the prior
26-turn proof. The depth-16 one-excursion test otherwise uses only wholly
covered A orbits. At the largest threshold it covers 159,653,790 positions
by actual ten-move entrances into those orbits. [The 353 representatives](results/deep32-reps.txt)
of the remaining 13,410 positions have [Lean certificates](../lean/Fto/Survivors.lean).
The [audit](check_deep.py) replays the certificates and expands their
orbits independently. This includes positions already proved directly.
Counts from overlapping tests must not be added.

The combined calculation gives computer evidence that a position requiring
over 32 turns would need at least 33 side-tagged signatures, subject also
to the published 23-turn finish and depth table. The mask traversal, route
enumeration, transfer and comparison with the certificate inputs remain
outside Lean. [ManyRoutes](../lean/Fto/ManyRoutes.lean) separates the direct
proofs from the conditional counting consequence.

## Direct proof through twenty signatures

The layers at 16, 18 and 20 add 2,350,080 starts on 2,448 noncorner
bases. There are no other nonempty layers strictly between 12 and 21.
The [49,428 representatives](results/new20-queries.log) produced 866,052
endpoint requests. The [GPU-assisted replay](results/new20-recover14.log)
recovered 49,408 words. Previously checked words covered sixteen more,
and the CPU solver found the final four.

[Twenty.lean](../lean/Fto/Twenty.lean) combines 12 new base orbits with
the original 38. It checks every legal corner completion without relying
on the transfer. [The independent audit](results/wide-bases.log) counts
10,236 distinct bases and 9,826,560 fixed-corner positions in their union.
The route-count classification remains external. The 13,410 survivor
positions from the previous section overlap these sets.

## Label count and exact edge costs

Reoptimizing after the direct checks through 20 gives the same minimum
label count and weight in the [external optimization](results/opt20-optimization.log).
Granting the full transfer through 32 gives a [different minimum count](results/opt32-optimization.log).

| Choice | Labels | Projection weight | Exact edge representatives |
| --- | ---: | ---: | ---: |
| 76929280 | 10 | 1,788 | 531 |
| 25358340 | 8 | 2,160 | 612 |

[DeepOptimal](../lean/Fto/DeepOptimal.lean) proves all three minima on
62 necessary clauses extracted from the latter test, namely 8, 1,788
and 531. The kernel derives the cost list from the stabilizer maps.
The source of the clauses is computational. For a fixed choice of whole
labels, neither the weight nor the number of exact edge representatives
can decrease below the current values under these inputs. This leaves
open the possibility of choosing endpoints according to the position.

## Repeated first returns

A path may make another excursion as soon as it reenters the target.
Each excursion lasts three to five turns, with the same first-return
lists as the [single-excursion search](results/ret-2-15.log). Keeping at
most 96 exact witnesses per key gives the following counts on the ten
labels. Each row is a fresh computation. Slot collisions can discard
different witnesses in different experiments.

| Depth | Left with one excursion | Left allowing repetitions |
| ---: | ---: | ---: |
| 15 | 7,326,542,374,031 | [6,442,135,778,765](results/repeat-15.log) |

The [uncapped CPU check](results/repeat-cpu-13.log) agrees on the numbers
of keys reached through 12 and 13 and leaves at most as many unresolved
positions as the GPU. The independent mask replay in check_census.py
applies to the new logs too. These are computational checks.

## Two disjoint choices for the tenth move

The labels fall into three groups under right A shifts. Label zero is
unavailable at depth ten. The [two other groups](results/families.log)
can each be used on their own. They cost more whole positions than the
ten-label choice, but the 11-label group leaves fewer positions uncovered
in the depth-16 experiment with one excursion.

| Choice | Direct starts | Finish positions at budget 22 | Still unchecked in this search |
| --- | ---: | ---: | ---: |
| Ten labels | 4,780,800 | 51,387,291,648,000 | 4,006,948,627,063 |
| [Eleven](results/ring11-opt.log) | 28,800,000 | 74,494,328,832,000 | 2,568,572,161,936 |
| [Fifteen](results/ring15-opt.log) | 391,680 | 83,806,119,936,000 | 6,726,423,396,801 |

These are alternative sufficient tests. The two finish sets are disjoint.
The *starting* sets overlap by 138,240 positions. The
[single-label counts](results/focus20.log) for the original ten-label rule
count supports after intersection with that mask and remove the earlier
direct solutions through 20 signatures.

We kept the 50 existing corner tables. After removing their bases, the
two groups required 559,666 new representative words. A 12-turn prefix
search recovered 558,439, a 14-turn search recovered 1,223, and the
remaining four were solved using the CPU solver and its cache. The
[orbit census](results/family-bases.log) expands the combined 157 tables
to 38,052 disjoint bases, each with 960 fixed-frame corner choices.

The Lean [corner proof](../lean/Fto/FamilyCover.lean) checks all 1,808,640
spatial words and all legal corner completions of the transformed bases.
The [two compatibility checks](results/family-join.log) use 50 and 11
representatives respectively, each with 81 exact edge arrangements.
[Family.joined32](../lean/Fto/FamilyJoined.lean) now requires two one-sided
comparisons for the chosen group and uniform finishes in 22 or 23.
The count of starts and the assignment of every missing projection to
the lists still depend on the external census.

### Repeated excursions through depth 16

The [depth-16 computation](results/repeat-16.log) uses prefixes with
any number of first returns, each of length three through five. It
leaves 7,571,321,495,551 positions across the target and 3,252,035,166,002
in the ten-label set. On the [11-label plan](results/families.log)
3,120,895 of 4,065,600 keys are completely covered by the selected
witnesses. Across all keys, the remaining weighted count is
2,109,854,967,472 out of 74,494,328,832,000.

In the [transfer test](results/repeat-transfer16.log) on starts with
at most 32 signatures, the two traversals leave 13,410 and 11,226
respectively. Their union leaves 11,070 in 299 symmetry classes. We
checked containment in the 13,410 previously handled by direct solutions.
Each traversal discards some witnesses when its 96 slots fill, so the
second is not guaranteed to subsume the first.

The new [longer excursion table](results/long-jumps.log) groups six- and
seven-turn first returns by cyclic relabelling of the edge pieces of each
A colour. There are 1,985,592 quotient words. The exporter checks their
160,832,952 lifted destinations against exact configurations.

## Native finish certificates for the 11-label family

[KeyBatch](../lean/Fto/KeyBatch.lean) checks words in the same spatial
coordinates as the reduction. A key consists of a ring type and the
colouring of the twelve opposite centres after undoing the corner action.
An initial A-only word selects a position in its orbit. A second word
solves that position. The initial word can have any length, since the
proof can replace the difference between any two A shifts by at most
eleven turns. The kernel enforces the A-only restriction even for
malformed bytes.

[The native search](key_search.cpp) reads only the 60-site moves, frames,
symmetries and ring bases. It constructs the 37,260 reachable patterns
within a single orientation, the 11,520 corner actions and the 933,120
combined A actions. It replays each exported word. A second
[converter](key_pages.py) checks each key and both words again after
padding. For each of the two lists, a [packed order comparison](../lean/Fto/KeyOrder.lean)
in Lean proves strict lexicographic order within each page and checks
the page boundaries.

| Length of second word | Keys | What the kernel checks |
| --- | ---: | --- |
| [Up to 11](results/native-keys.log) | 607,578 | All A shifts solve in 22. The keys are distinct, balanced and belong to the prescribed family. |
| [12 additional](results/native-keys12.log) | 576,206 | All A shifts solve in 22, including all 32 exceptional offsets. The second list is duplicate-free and disjoint from the first. |

Lean verifies disjointness **between** the two lists. The first
list accounts for 566,943,183,360 key and shift pairs. Weighting ring
types by symmetry gives 11,181,360,476,160 physical target positions,
the same total as the separate Rust census through depth eleven. These
last counts use the external enumeration and orbit sizes.

For the second list [SparseFinishes](../lean/Fto/SparseFinishes.lean)
reduces the remaining work to at most 18,438,592 specified shift tests.
The reference position for each test is determined by the packed word.
[Alternate anchors](key_tails.hpp) solve more of those tests. The
[independent checker](audit_tails.py) replays every useful word, composes
the two corner permutations and consults the actual distance masks in
Lean's ShellData file. These totals include all useful intersections
and use external replay.

| Maximum length | Keys fully covered out of 576,206 | Unchecked shifts |
| --- | ---: | ---: |
| [12](results/audit12.log) | 346,491 | 7,309,617 |
| [13](results/audit13.log) | 551,032 | 694,131 |
| [14](results/audit14.log) | 572,705 | 40,479 |

These counts use the same reference words, and must not be added to the
GPU census. The final proof below closes all relative tails for this list.

### When the second solution costs thirteen turns

[Relative13.twoAnchors](../lean/Fto/Relative13.lean) gives a sufficient
test without checking 32 separate targets. Let the first and second
A displacements be u and v, with solutions of length at most 12 and 13.
View the first displacement from the second using the word v⁻¹u.
The only possible exceptional corner permutations are then the relative
permutation and that permutation composed with the fixed flip. If both
rows have all 81 edge offsets within nine moves, every exceptional shift
costs at most 9 + 13. All other shifts already cost at most 10 + 12.

[The kernel count](../lean/Fto/FastCount.lean) accepts 9,582 of 11,520
row indices. The [test](../lean/Fto/FastPair.lean) checks the supplied
partner permutation and both complete masks. This is a sufficient test.
Its acceptance rate is unrelated to the distribution of actual witnesses.

### Checked pairs of twelve-turn solutions

[Twin](../lean/Fto/Twin.lean) checks a second solution in parallel with
the original list of length-12 keys. On a marked lane it checks that the
two corner actions differ, even after composing with the fixed flip.
The exceptional shifts of the two solutions are then disjoint. This
covers every shift on that lane. No assertion about the accuracy of the
external search masks is needed.

[MarkedCount](../lean/Fto/MarkedCount.lean) certifies 346,389 marked
lanes. The kernel checks that the flags are binary, so a block of at most
240 bytes can be counted by reducing its value modulo 255. This leaves
229,817 keys with at most **7,354,144** shift tests altogether. The
[conditional bound](../lean/Fto/TwinFinishes.lean) needs only these
unmarked tests instead of all 18,438,592. The external result for two
length-12 solutions is slightly stronger because it also allows the
edge offsets and multiple witnesses to resolve a key.

### Applying the relative test in parallel

The generator [orbit13.py](orbit13.py) starts with the tetrahedral
symmetries on four alternate faces, inversion, and composition with the
global flip. It finds 128 representatives covering the passing rows.
For proof purposes these operations only suggest indices. Lean checks
[all 12,288 choices](../lean/Fto/AllOrbit13.lean) of representative,
symmetry, inversion and flip separately, including the exact permutation
identity and both depth-nine rows. No invariance assumption about a
computed distance table is needed.

[SelectTips](../lean/Fto/SelectTips.lean) applies these choices to many
lanes in parallel. [TipMatch](../lean/Fto/TipMatch.lean) proves the two
corner sticker rows uniquely identify each tip and recovers the relative
permutation from the comparison. The [new pages](../lean/Fto/TripleList.lean)
reference the original primary and twin pages. Each marked lane either
already passed the two-twelve test or now has a compatible alternate
solution of length thirteen.

[TripleFinishes](../lean/Fto/TripleFinishes.lean) verifies **509,821**
marked lanes, including the 346,389 already covered. It reduces the
second-list obligation to at most **2,124,320** shifts across 66,385
keys. The supplied 13-turn witness need not be optimal. Restricting
the check to pairs with two complete depth-nine rows explains the gap
to the external count, which also uses partial rows and intersections.

### Bounded breadth comparison

[beam.cu](beam.cu) keeps a second frontier for intermediate A turns,
separate from the table of anchors that end with a B turn. Each retained
value is an exact displacement. Slot collisions can discard candidates.
The program checks the inverse decoding of all normalized patterns,
colourings and corners before expanding them. With 40 transient slots,
96 anchor slots, an initial search through depth 14 and excursions up to
length seven, the [depth-16 run](results/beam147-16.log) left
4,225,158,690,330 unverified positions on the ten labels. The previous
repeated-excursion run was stronger overall.

Some witnesses are complementary. The [combined transfer](results/merged-transfer.log)
on the bases with at most 32 signatures left 10,998 of 159,667,200
eligible starts using whole-key coverage, down from 11,070. All these
survivors belong to the previously checked direct set. This comparison
does not change the global upper bound or add to the native key count.

### Closing all 40,479 individual search cases

The depth-14 intersection left 40,479 concrete positions across 3,501
keys. [tail_requests.py](tail_requests.py) builds the 60-site positions
from the original reference and exceptional offset, rotates to the fixed
corner, and checks the conversion to 72 stickers by round trip. The
[recovery code](recover.rs) takes an empty first-phase route. It verifies
each solution on the physical puzzle even when intermediate moves leave
the restricted region. Python then undoes the rotation and checks the
word again on its original 60 sites.

| Search added in order | Replayed | Remaining |
| --- | ---: | ---: |
| Prefix through 15 in the original region | 37,251 | 3,228 |
| Three- to five-turn return from step 8 or later | 2,040 | 1,188 |
| Same return beginning before step 8 | 850 | 338 |
| Six- or seven-turn return beginning at or after step 8 | 74 | 264 |
| Longer return beginning at steps 0–4 | 218 | 46 |
| Longer return beginning at steps 5–7 | 19 | 27 |
| Prefix through 16 with an early short return | 20 | 7 |
| Prefix through 16 with an early long return | 4 | 3 |
| Unrestricted CPU solutions | 3 | 0 |

The [word archive](results/tail-words.tsv) has one row per position
with ring, colours, offset index, solved frame and moves. Each hexadecimal
digit of the final field is a native turn in execution order. The
[archive audit](results/archive.log) reports lengths 17 through 22.
The [Lean replay](../lean/Fto/TailBundle.lean) covers all 66,385 keys
left over from the compatible-pair tests. It checks the correspondence
between [58 compact pages](results/compact.log) and their source keys.
For each compact page it checks the complete list of 32 offsets, with
a word of at most 22 turns from each shifted state. The [212 groups](results/final-groups.log)
hold 2,124,320 solutions in all. The 40,479 recovered words above are
included in that count.

[MergeProof](../lean/Fto/MergeProof.lean) checks that a strictly ordered
list of the same total length comes from the two source lists. The
[110 merge pages](results/merge-inputs.log) certify disjointness without
trusting the search order. [Union.census](../lean/Fto/CompletedKeys.lean)
proves that 1,183,784 distinct balanced keys belong to the required family
and every A shift of each key solves in at most 22 moves. This is 29.12%
of the 4,065,600 key space for the eleven labels. Using the external
orbit weights gives 21,719,808,737,280 physical targets. Neither ratio
measures progress on arbitrary starting positions. The three premises
of `Union.reduce32` concern the two entrance comparisons, the other
short keys and the 23-turn finishes.

### Keys first seen at length thirteen

[Thin9](../lean/Fto/Thin9.lean) proves that a single thirteen-turn
solution leaves at most 2,489 specified shifts. The kernel checks both
the length of the list and its sufficiency. The following search uses
that list's counterpart in the external subgroup table.

The [new search](key_thirteen.hpp) starts by excluding all keys in the
two earlier lists. Write D for the 2,489 misses of the nine-turn subgroup
ball, and u and v for two setup displacements. A shift x relative to the
first setup survives both anchors precisely when x and v⁻¹ux are in D.
Enumerating the 2,489² ordered pairs once builds a lookup table for every
relative displacement. The [audit](pair13.py) finds that 63,732 of
933,120 entries are empty. A third solution needs testing only on the
remaining shifts. Sampling results in [the log](results/pair13.log) are
diagnostics, never used for coverage.

[Independent replay](results/audit-new13.log) checked all 1,543,006
recorded words on 800,707 new keys. Intersections resolved every shift
on 296,475 keys, including 22,555 settled with two solutions and 257,223
with three. The other 504,232 keys have 885,757,370 unchecked shifts.
Of those, 883,659,714 belong to the 355,026 keys with just one recorded
solution. A further 2,081,109 of the 4,065,600 possible keys in this
family are outside all three lists. The new search totals are external.

[PairNine](../lean/Fto/PairNine.lean) proves that checking the
intersection of two small candidate lists suffices for a triple of
thirteen-turn solutions. For each ordered pair of misses p and q,
a bucket indexed by the first five tip images of p q⁻¹ and the edge
difference must contain p. Collisions can add candidates. The formal
completeness hypothesis rules out false negatives. The small tests
check the sign convention. The full table of 6,195,121 pairs remains
an open certificate obligation.

### First returns in native coordinates

[The return generator](native_returns.hpp) works on the 460 shapes
obtained by cyclically relabelling each of the four edge triples. It
lifts each return to 81 patterns. A return of length at most seven
has no intermediate point more than three moves from the region.
A [separate test](test_returns.cpp) uses the 60-site maps to replay each
representative, check the first return time and verify all relabellings.
It reproduces the [five Rust counts](results/native-returns.log).

A first-return word begins and ends on the opposite set of faces.
The ordinary A-word search therefore restarts at its root. Additional
returns are allowed while the total length fits. The search can miss
solutions. Its exported words are checked on the full state.

| Search | Distinct keys found | Outside the earlier two lists |
| --- | ---: | ---: |
| [At most 11](results/newret711.log) | 625,660 | 79,725 |
| [At most 12](results/newret712.log) | 1,548,641 | 533,014 |

The rows are cumulative. [Comparison](results/return-keys.log) finds
338,622 of the 533,014 keys also occur in the thirteen-turn search.
[ReturnShort](../lean/Fto/ReturnShort.lean) checks 79,725 distinct keys
and all their shifts. For the 453,289 additional length-12 keys, the
[alternate-word search](results/ret7-tails12.log) and [independent
audit](results/ret7-audit12.log) find 144,351 complete keys with
9,851,060 remaining shifts across the rest.

[ManyMerge](../lean/Fto/ManyMerge.lean) accepts any number of input
streams. Each packed output lane must select a live source from the
same ring. Strict order across and within [155 output pages](results/return-merge.log)
and equality of lengths then prove there were no duplicate inputs.
The [combined census](../lean/Fto/ReturnBase.lean) now gives 1,263,509
distinct balanced keys with a 22-move solution for every A shift.
All 1,716,798 keys across the four input lists have at most 32 specified
exceptions each. [KeyBound](../lean/Fto/KeyBound.lean) bounds the
eleven-label key space by partitioning first by ring and then by the
next colour. The kernel checks all 256 combinations of remaining quotas.
In particular, a duplicate-free list of balanced short keys with an
unsolved shift can have at most 2,802,091 entries.

The [13-turn extension](results/ret7-tails13.log) of the return search
and [replay](results/ret7-audit13.log) leave 928,292 shifts on 32,141
keys of the fourth list. The remaining 421,148 keys pass the external
intersection test.

### Repeated returns through seven turns

The [CUDA extension](return_kernels.cuh) permits short and long first
returns in any order within the prefix budget. The split at depth eight
assigns long starts at depths 0–3 to the host, depths 4–7 to one block
per source and later starts to the recursive GPU traversal. It uses the
previously [checked lift](results/long-jumps.log) of the 460 shapes.
The 96 slots per key can still drop useful solutions.

| Prefix limit | Unresolved positions across all labels | Unresolved positions on eleven labels | Complete keys on eleven labels |
| ---: | ---: | ---: | ---: |
| [12](results/seven-12.log) | 102,910,994,412,231 | [42,996,929,328,440](results/seven-12-families.log) | 1,314,794 |
| [13](results/seven-13.log) | 58,745,023,839,816 | [21,501,850,865,856](results/seven-13-families.log) | 2,230,464 |
| [14](results/seven-14.log) | 22,979,178,414,661 | [6,832,844,962,656](results/seven-14-families.log) | 2,906,516 |
| [15](results/seven-15.log) | 8,178,371,594,158 | [1,945,298,499,144](results/seven-15-families.log) | 3,318,746 |
| [16](results/seven-16.log) | 3,062,371,848,293 | [624,947,887,208](results/seven-16-families.log) | 3,462,514 |

The depth-16 run covers 99.16% of the 74,494,328,832,000 short target
positions. It leaves 1,320,350,611,936 fewer positions unresolved than
depth 15. A partially covered key can account for many solved positions.
[Independent counting](results/seven-compare.log) in the native solver
agrees on each shortest observed depth through 12 on the eleven labels.
For this comparison each key uses its shortest available solution.
The Lean proofs can keep an earlier twelve-turn reference even when
a new eleven-turn word exists. These histograms alone give no correspondence
between GPU key IDs and Lean witnesses.

### Testing smaller tables for entrance comparisons

The [projection test](projection_test.py) enumerates the 11,520 corner
actions on opposite centres. The 369,600 balanced colourings split into
66 orbits. If b = r ∘ g with representative r and corner action g, then
b ∘ c⁻¹ = r ∘ (c ∘ g⁻¹)⁻¹. This allows exact table reuse. The
[seeded test](results/projection-test.log) compares 311,040 transported
bits to direct queries, with one sampled endpoint per shape class.

Dropping flips has a substantial cost. Among 60 sampled endpoints with
one normalizer, 29.46% of corner assignments fail the complete-key
test. If a permutation is retained whenever any of its flips fails,
96.48% of permutations survive. The samples are random target endpoints.
The test does not estimate correlations among different routes from
the same start.

### All-shift proof for the return-path pairs

[ReturnPair](../lean/Fto/ReturnPair.lean) checks a 12-turn primary
and one alternate solution of at most 13 turns. For some secondary
solutions of length 12, appending one A turn to the setup and prepending
its inverse to the solution gives a compatible relative corner index.
Both words are replayed after this change. The [generator](return_pairs.py)
finds 19,155 direct twelve-turn matches, 7,438 shifted matches and
350,381 direct thirteen-turn matches.

[ReturnCensus](../lean/Fto/ReturnCensus.lean) checks 376,974 marked
entries in the fourth list. The selected entries are a sublist of the
four-way merge inputs, so the count cannot include any duplicate keys.
This gives **1,640,483** distinct, balanced keys with every A shift
solvable in at most 22 moves. The kernel bounds any list of exceptional
keys by 2,425,117. It also checks the remaining obligation of 2,442,080
specified shift tests on 76,315 unmarked entries. The [external replay](results/ret7-audit13.log)
uses additional solutions, which explains its smaller remaining count.

### Reverse recovery on the original tails

[Reverse search](reverse.cpp) indexes 6,142,294 known shifted solutions by
ring and balanced B colours. Starting at a particular unsolved shift, it
tries a short prefix and looks up a shortest bridge of A turns to a stored
solution. It undoes both frame changes and replays the resulting word on
all 60 sites. Failure to connect within a prefix budget is inconclusive.

On the original 40,479 requests, a [five-turn search](results/reverse5.log)
solved 40,462. An [eight-turn search](results/reverse8.log) solved the
last 17. [Python replay](reverse_check.py) independently checks the words
and writes the exact remaining requests in input order. This replaces the
individual recovery passes for these inputs. The existing Lean proof still
uses its original archive and the census is unchanged.

### Exact corner comparisons for alternate entrances

The [transport routine](transport.rs) reuses a failure mask for every
combination of 460 normalization lists and 66 B-colour representatives.
Each mask has 11,520 bits. The masks occupy 43,718,400 bytes and the
right-multiplication tables occupy another 22,118,400 bytes. A different
route may succeed for each of the 960 fixed starting corners. Processing
can stop as soon as no corner survives all failures.

On the [166,464 bases](results/seven15-transport.log) selected by the
32-signature filter, this method and the original direct computation
produced [byte-identical lists](results/seven15-check.log) of 7,398
unresolved positions at depth 15 with returns through seven. Earlier
searches handled 192 of these. The joint residual is 7,206, all in
the previously certified list of 13,410 direct cases. This tests the
two transfer implementations on this subset. The global entrance and
finish obligations remain open.

### Native thirteen-turn solutions with first returns

On the eleven labels, [the uncapped traversal](results/seven-new13.log)
finds 1,176,863 additional keys beyond the 1,716,798 reached through
twelve turns. A [second implementation](results/seven-audit-new13.log)
replays 2,488,252 retained solution words. The distance-nine failures
of a thirteen-turn solution comprise 2,489 relative shifts. Intersecting
them leaves 1,015,144,936 shifts across 622,576 keys. For 554,287 keys
the intersection is empty.

[PairOrbit](../lean/Fto/PairOrbit.lean) proves a general way to check
that no pair is missing. A relative corner determines a row. Check
distinctness and the defining relation in each representative row,
then transport it by conjugation and optional pair reversal. Two
different rows cannot contain the same ordered pair. If their sizes
sum to the size of the Cartesian product, they cover it.
[SmallNine](../lean/Fto/SmallNine.lean) also indexes by the difference
of the four edge trits. The signed permutation and reversal are undone
on the query before lookup. The [reduced audit](results/small-nine.log)
uses 335 corner representatives and 27,135 buckets with 255,965 pairs
to check the same 554,287 empty intersections. Instantiating these
generic theorems with the concrete tables remains open.

[Key translation](key_translate.py) matches every old key and its
shortest observed length through twelve. The original GPU run at
thirteen misses [32 native keys](results/key_translate_checked.log).
For each, a different spelling of a five-turn A block permits commuting
its last move across a B turn. The [permutation test](key_translate_test.py)
checks that this leaves the same action but lengthens a seven-turn
excursion to eight. The original GPU pruning rule discards the shorter
excursion while the longer one exceeds the limit. The optional
`OPEN_JUMP` build uses only the adjacent-turn test at jump entry.
The earlier GPU counts remain conservative.

### First returns through eight turns

The [Rust enumeration](results/eight-jumps.log) and the independent
[60-site native implementation](results/native-eight.log) count
11,963,784 eight-move excursions on the 460 shapes. There are 13,949,376
compressed returns of lengths six to eight. Rust replayed their
1,129,899,456 edge lifts against the exact 37,260-pattern table. The
native check replays each representative, tests first return and checks
that all 81 lifts commute with the site action.

[Native replay](results/eight-keys.log) confirms 113,165 additions to the
previous 1,716,798-key list through depth twelve. These comprise 13,860
solutions through eleven and 99,305 of length twelve. Among the additions,
94,566 already have thirteen-turn witnesses from the earlier traversal,
including 65,799 with empty intersections. This gives 18,599 new keys
outside **both** prior lists. The new [primary list](results/eight-prepare.log)
has 1,829,963 entries. These are external counts. A single solution of
length twelve still leaves up to 32 exceptional shifts.


### Comparing the two search orders

With seven-turn returns, the [adjacent-turn jump rule](results/seven-open-translate.log)
leaves three keys seen only by the native traversal and six seen only by
CUDA through depth 13. Both implementations retain one shortest spelling
for each A block. Changing the move order can change its last move, which
matters at the jump boundary. The boundary test therefore remains a
search heuristic. Both sets of witnesses can be used after replay.

With eight-turn returns, [the comparison](results/eight-open-translate.log)
finds identical shortest depths for all 4,065,600 keys through depth 13,
including unreached keys. The [primary list](results/eight-compare.log)
has 874,802 keys through eleven and 955,161 more at twelve. The
[native search](results/eight-new13.log) adds another 1,234,702 at
thirteen, giving **3,064,665** distinct keys. The [replay](results/eight-audit-new13.log)
checks 2,646,166 words for this last group. It covers all shifts on
601,025 keys and leaves 1,022,031,015 shifts on the others.

| Prefix limit | Unresolved positions across all labels | Unresolved positions on eleven labels | Complete keys on eleven labels |
| ---: | ---: | ---: | ---: |
| [12](results/eight-12.log) | 99,985,353,929,810 | [41,033,671,062,784](results/eight-12-families.log) | 1,398,159 |
| [13](results/eight-13.log) | 53,594,337,130,066 | [18,185,391,874,360](results/eight-13-families.log) | 2,390,320 |
| [14](results/eight-14.log) | 18,530,677,454,189 | [4,382,625,815,168](results/eight-14-families.log) | 3,100,744 |
| [15](results/eight-15.log) | 5,810,114,796,358 | [973,573,390,624](results/eight-15-families.log) | 3,499,151 |

As a separate check, the [seven-turn depth-14 replay](results/ret7-audit14.log)
on the existing 453,289 twelve-turn primaries tests 1,164,154 additional
solutions. This leaves 44,675 of their 14,505,248 shift tests unresolved.
The reverse search uses different solutions for those same keys.

### Kernel verification of the nine-turn table

[The complete table theorem](../lean/Fto/NineComplete.lean) discharges
the premise of [NineTest.finish](../lean/Fto/NineTest.lean). The
representative tables store 255,965 pairs across 27,135 buckets.
The 11,520 corner transports account for every ordered pair of the
2,489 exceptional shifts. This proves the lookup is sufficient to
check any number of additional thirteen-turn solutions. Actual words
for each covered key are separate inputs.


### First returns through nine turns

[Quotienting the 460 source rows](quotient.rs) by the 24 symmetries of
solved leaves 27 representatives. A lookup renames the moves, conjugates
the destination and then applies one of 81 cyclic edge relabellings.
The [nine-turn enumeration](results/orbit-jumps9.log) has 77,131,176
return paths of length nine, stored in 4,306,705 entries. The complete
table for lengths six through nine occupies 56,515,516 bytes.

[Host decoding](results/orbit-compare.log) checked every original word
and all 1,129,899,456 lifted destinations through length eight. A separate
depth-13 comparison with seven-turn jumps produced [identical count
files](results/orbit7-check.log) with and without compression. Both runs
use the adjacent-turn boundary convention. The longer tables supply
additional candidates, with no exhaustiveness assumption about the
resulting physical solutions.

| Prefix limit | Unresolved positions across all labels | Unresolved positions on eleven labels | Complete keys on eleven labels |
| ---: | ---: | ---: | ---: |
| [12](results/orbit9-12.log) | 98,463,562,865,534 | [40,242,800,951,760](results/orbit9-12-families.log) | 1,437,148 |
| [13](results/orbit9-13.log) | 51,325,733,987,296 | [17,163,273,688,336](results/orbit9-13-families.log) | 2,459,998 |
| [14](results/orbit9-14.log) | 16,762,162,302,516 | [3,778,612,369,184](results/orbit9-14-families.log) | 3,175,828 |
| [15](results/orbit9-15.log) | 4,895,175,572,063 | [755,898,884,760](results/orbit9-15-families.log) | 3,563,140 |

### Shared finishes for unresolved starts

At depth sixteen the [accelerated transfer](results/seven16-transport.log)
and the [direct calculation](results/seven16-check.log) agree on the same
4,230 unresolved starts among 159,667,200 eligible positions through
32 signatures. The [requests](results/point16-requests.log) contain
27,498 route choices and 736 distinct normalized endpoints. A separate
[sticker calculation](route_cover.py) groups the endpoints into 669
symmetry classes and checks every move relabelling used in replay.

Reverse search found [641](results/point16-rev6.log), [26](results/point16-rev9.log)
and [two](results/point16-rev11.log) solutions in the successive passes.
The [greedy selection](results/point16-check9.log) before the last pass
already covers all 4,230 starts with 129 distinct finishes. No claim
of minimality is needed. Lean checks [the 669 finishes and all 4,230
complete words](../lean/Fto/SharedRoutes.lean) independently. These starts
were already in the direct list. The new proof gives reusable bounds on
the intermediate positions. The correspondence with the external route
census and the size of the greedy cover are checked outside Lean.

On these same 4,230 starts, the nine-turn table through prefix depth
fourteen leaves [4,182 starts](results/point16-partial14.log) when
restricted to wholly covered keys. Testing the exact corner and edge
shifts on incomplete keys brings this down to 438. These counts rely on
the search table. They are separate from the replay proof above.

## Starts with up to forty endpoint signatures

The [extended histogram](results/routes40.log) has 1,882,575,360 such
starts, including 138,240 simultaneous depth-eleven cases. If the sum of
the side counts is at most 64, at least one side has count at most 32.
The previous table gives its count exactly. On the other side, only
slots with a compatible edge orbit and a sufficiently cheap partner need
a new search. At cutoff 40 this took 73,444 searches over 4,541,485
shortest words. The calculation reproduces all previous histogram rows.

[fold.rs](fold.rs) groups the 1,961,016 edge and centre bases under
48 colour symmetries and twelve rotations. A colour change can require
different rotations for different corners. Keep all twelve orientations
of each of 3,704 representatives and the original 144 direct bases,
giving 44,592 rows. [fold_join.rs](fold_join.rs) obtains the identical
file by lifting only the cheaper side and counting each orbit with its
stabilizer. A [separate sticker check](results/fold40-check.log)
regenerated every base from the retained rows.

Using the seven-turn return table at depth sixteen, direct evaluation
and [corner transport](results/fold40-transport.log) agree. The 472
unresolved folded rows expand to exactly the same 4,230 starts as at
cutoff 32, all with Lean replays. There are no extra misses among the
1,722,769,920 additional starts. The census, correspondence and coverage
table are external. [ExtendedRoutes](../lean/Fto/ExtendedRoutes.lean)
formalizes the conditional counting step. The larger cutoff still treats
only a small fraction of all starts.

## Counting the other sixteen labels

[KeyBound](../lean/Fto/KeyBound.lean) bounds distinct balanced keys by
4,065,600 on the eleven short labels and 5,913,600 on their complement.
For a key on the latter labels, one verified twelve-turn word suffices.
[LongFamily](../lean/Fto/LongFamily.lean) uses the eleven-turn subgroup
theorem for every shift of that key. The reduction needs a 23-turn proof
for each unlisted long key, a 22-turn proof on the short family and the
single entrance inclusion.

## Every shift of the 1,716,798 short keys through twelve

The 76,315 unmarked twelve-turn keys have 32 possible exceptions apiece.
The depth-thirteen native solutions cover 1,513,788 of those 2,442,080
shifts. Reverse search [recovered 912,454](results/ret7-reverse4.log)
of the remaining 928,292 in the first pass. The next three passes found
[15,544](results/ret7-reverse6.log), [291](results/ret7-reverse8.log)
and [three](results/ret7-reverse10.log) more.

[ReturnClosure](../lean/Fto/ReturnClosure.lean) connects each compacted
row to its original key. The kernel checks all [274 packed groups](results/ret7-groups.log)
through 46 bundles. [ReturnComplete](../lean/Fto/ReturnComplete.lean)
combines these witnesses with the previous pair and subgroup proofs.
Every shift of 1,716,798 distinct balanced keys now has a solution of at
most 22 moves. Any list of distinct exceptional short keys therefore has
length at most 2,348,802. The coverage theorem does not require the
external search to have found every possible twelve-turn word.

## Ten-turn return table

On a ten-turn walk leaving the stored radius-four graph, step five
must leave it and step six must return. [Excursions](excursions.rs)
computes those two steps together. This avoids storing layer five.
The [new length](results/orbit-jumps10.log) contributes 541,459,536
paths represented by 30,250,410 records. The generator checks 848,087,568
conjugate replays over all stored lengths. A compressed record uses
the upper header byte at bits 20 through 27 for moves nine and ten.

All 5,086,572 earlier records agree [byte for byte](results/orbit10-prefix.log)
with the nine-turn file. The [independent host check](results/orbit10-compare.log)
also gives the same 1,129,899,456 lifted destinations through length eight.
The new CUDA path handles ten-turn returns after two or three initial moves
in a separate pass to bound host memory. These checks concern the table.
GPU coverage using the new length needs its own tests.

With nine-turn returns at prefix depth fifteen, [exact shift lookup](results/point16-partial15.log)
uses 24,705,486 saved witnesses on 1,971,675 partial keys. Of the same
4,230 starts, 3,408 remain when only complete keys count and twelve
remain when partial keys count too. These starts have direct certificates
independently of the comparison.

## The complete mixed-depth comparison

Take **all** starts with one side at distance eleven and one at ten,
with no signature cutoff. The [join](results/mixed.log) matches 47,658
depth-ten slots against the 81 lifts of each of the three depth-eleven
slots. Minimizing the edge permutation first reduces the number of
symmetries that need the centre comparison. Ties at the least full
tuple give the stabilizer order. The [native orbit audit](results/mixed-check.log)
independently recovers 75,659 orbits with a total of **41,153,495,040**
fixed-corner starts over both orders. The old 144 bases at (11,11)
are handled separately.

The twelve rotations of each orbit representative require 907,908
rows with 960 corners each. The [depth-fifteen comparison](results/mixed-transfer.log)
uses nine-turn returns. Complete keys miss 458 of the 871,591,680 tests.
Testing the exact shift against partial keys covers 457 more. The last
case expands to twelve starts, precisely rows 4032 through 4043 of
[SharedRoutes](../lean/Fto/SharedRoutes.lean) using zero-based numbering.
Each has a verified solution of length 32. This gives coverage of the
mixed branch under the external search and identification assumptions.

[Fold.expand](../lean/Fto/Fold.lean) proves the symmetry reduction for
any bound. Two packed corner columns locate all possible normalized
corners in a block of 960 of the 11,520 stored corner rows.
[Mixed.residual32](../lean/Fto/Mixed.lean) checks the remaining representative
against row 4042. Mixed.reduce32 allows a transfer to a previously proved
key or a pointwise hit on a valid list of anchors. One comparison with
the eleven side first suffices. The census inclusion, validation of the
external transfers, the general 23-turn finish and the (10,10) branch
are premises. The latter contains 1,155,720,331,430,841,600 starts.

## Small signature counts on either side

For a (10,10) start let the two counts be the numbers of different
shortest-route signatures on its two sides. [The minimum census](results/minimum.log)
groups by their minimum. Row 33 collects all minima strictly above 32.
For each positive minimum through eleven, the join lifts only slots
at that minimum. It excludes partner slots with a smaller count, then
deduplicates equal minima by symmetry. The partner can have any larger
count. All five nonempty layers passed the nine-turn depth-fifteen
transfer with no residual starts.

The separate [sum cutoff of 48](results/routes48.log) contains
30,019,991,040 positions including the direct cases. Its one retained
miss is the same as in the mixed comparison. [The union audit](check_layers.py)
merges the sorted rows and computes the physical orbit sizes of shared
rows independently. It uses census totals for the marginals and the
transfer logs for completion. It checks the residual words on stickers.
The [seven groups together](results/layers.log) account for
379,425,600,000 starts including direct controls, after removing overlaps.
These are external checks on about 0.000033% of the depth-at-least-ten
intersection. The large minimum layers still require another argument.

## Thirteen-turn anchors for 71.18% of the short keys

The seven-turn return search supplied a primary witness for 1,176,863
further keys. The Lean kernel checks those words on all native sites,
and [a five-way merge](../lean/Fto/ThirteenMerge.lean) proves that the
108 new pages and four earlier streams have disjoint entries. In total
2,893,661 distinct balanced keys have at least one checked anchor through
thirteen turns. At most 1,171,939 other short keys remain.

[Thirteen.complete32](../lean/Fto/ThirteenClosure.lean) states exactly
what still suffices. Each new anchor has at most 2,489 possible tail
exceptions, compared with 933,120 possible shifts. The earlier 1,716,798
keys already have complete shift proofs. The tail obligations, other
short keys, long-family finish and entrance inclusion remain open.

## One entrance search for all spatial corners

A fixed edge and centre base admits 11,520 spatial corner states.
[Spatial.routing](../lean/Fto/Spatial.lean) proves that every word
induces a corner map independent of the rest of the state. A union of
certified masks covering those rows suffices for the entire symmetry
orbit by Spatial.packedCover.

[The spatial traversal](spatial.rs) uses one base per orbit. For each
of twelve rotations, apply the inverse rotation to a fixed corner row.
The program checks all 11,520 resulting rows for distinctness and checks
the rotation and checkerboard exchange on the corner stickers. At a
leaf the initial corner multiplies the endpoint corner on the left.
For the opposite side, conjugate the rotation before multiplying.
A failed row is rotated back into the fixed frame for direct replay.

The [comparison](results/spatial13.log) on the combined cutoff of 32
and all mixed-depth starts gives the same partial counts and identical
residual stickers as the earlier traversal. The mixed search visits
543,034 endpoints instead of 4,371,956. The minimum-12 and minimum-13
layers together required 22,045,144,320 spatial tests. All passed with
complete keys. The union through 13 includes the direct, mixed and
sum-48 cases, for 1,432,744,035,840 distinct starts. The external table
and correspondence to the physical Lean masks remain unverified.

## Testing whole depth-ten projections

[Uniform.uniform32](../lean/Fto/Uniform.lean) proves a sufficient
one-sided test. Collect every opposite colouring that can fail on any
short shape under any normalization. Use the first route to restrict to
those colours, then test the relative permutations induced by other
routes. [The rotation argument](UNIFORM.md) reduces the 11,520 spatial
corners to 960. An empty intersection handles all 81 edge lifts.
The actual failure table, entrances and empty intersections are external.

Using nine-turn returns at prefix depth fifteen, the five initial
examples and 125 of 128 [pseudorandom depth-ten slots](results/uniform15.log)
passed with at most twenty routes. The other three slots left 20,976,
one and one colour–corner pairs. [Testing all orientations and actual
edge lifts](UNIFORM_REFINE.md) cleared all three using complete keys
at budget 22. The [refined results](results/uniform-refine.log) include
one control. The sample is uniform over slot indices, without weighting
by physical multiplicity. It gives no universal bound.

## The first 1,901,840 complete long-family keys

For the sixteen labels assigned a budget of 23, merge the ordinary native
twelve-turn witnesses with those using first returns through length eight.
[The independent replay](results/long23-pages.log) records the sorted key
hash for each label and compares the shortest observed histogram with the
GPU run. The [174 Lean pages](../lean/Fto/LongList.lean) prove the keys
are distinct and on the specified labels. They replay a solution of
length at most twelve from an A shift of each key. The subgroup bound
adds at most eleven from any other shift. Thus 1,901,840 distinct keys
have a checked 23-turn finish, leaving at most 4,011,760 exceptional
keys on this family. This is a separate budget from the 22-turn family.

## Minimum fifteen and deeper returns

The [extended audit](results/spatial15.log) finds no remaining rows at
minimum 14 or 15. The cumulative count is **3,611,721,346,560 distinct
starts** after removing overlaps, including the mixed branch, direct
cases and combined cutoff of 48. The new layers use the same nine-turn
return database at prefix depth fifteen.

At prefix depth sixteen the [nine-turn search](results/orbit9-16-families.log)
has complete 22-turn coverage on 3,692,138 of the 4,065,600 short keys.
It leaves 184,078,938,424 of 74,494,328,832,000 short target positions
unchecked. [Pointwise lookups](results/point16-partial16.log) also cover
all 4,230 starts in the earlier direct replay test. These positions were
already in the total above. The GPU witnesses and the all-shift keys
proved in Lean use different representations and cannot be added.

The [ten-turn return search at depth fourteen](results/orbit10-14-families.log)
leaves 2,941,211,710,256 short targets. Its counts through depth fourteen
pass the histogram and nested search checks in check_census.py.

### Transposed corner masks

[Transposed.uniform32](../lean/Fto/Transposed.lean) justifies intersecting
30 words per colouring instead of scanning the colours separately for
every corner. See the [derivation and tests](UNIFORM.md#transposing-the-corner-test).
The first consecutive block of 32,768 projections has 30,229 passes under
the external inputs. The other 2,539 require additional work.

## Two thirteen-turn anchors

[TwoAnchor](../lean/Fto/TwoAnchor.lean) checks two words per key on
native stickers. The first reduces a possible miss to the 2,489
exceptional nine-turn tails. The second rules those tails out for
41,217 keys using the certified relative-action lookup.
[DuoCensus](../lean/Fto/DuoCensus.lean) embeds these keys into the
thirteen-turn pages by matching marked lanes. The earlier proof of
disjointness from the twelve-turn list then applies. The kernel certifies
22-turn solutions for **all shifts of 1,758,015 distinct short keys**.
At most 2,307,585 other short keys can be exceptional. The count uses
only the supplied words and checked certificates, without assuming an
exhaustive search for anchors. The global bound remains conditional.

## Testing the open slots with all 27 shapes

[The second pass](UNIFORM_REFINE.md#pointwise-finishes) checks all
327,680 slots in the first ten blocks under the stated assumptions. It
uses exact shifts on 17,485 residual starts. [The weighted count](UNIFORM_MASS.md)
includes both checkerboards and accounts for overlap. The remaining
depth-ten slots and the verification of the physical inputs are open.

## A classifier for both sides

[SingleSide.joined32](../lean/Fto/SingleSide.lean) allows a different
ten-turn entrance for each physical position. Ranks through nine need
a single descending move or target membership. Rank ten needs a proof
for the fibre. Only pairs both ranked eleven require the old join.
A rank is an upper budget and need not be minimal. The
[more general version](../lean/Fto/ResidualGraph.lean) allows a list of
deferred slots at either of the two high ranks, provided the join is
certified for that list. Both versions still assume the 23-turn target
bound for shallow starts.

[ProductGraph.checked](../lean/Fto/ProductGraph.lean) factors closure
under every move into 22,336 centre and 20,697,600 edge checks. It uses
the five generators preserving the chosen checkerboard and only two
directed moves in the edge table. The other moves follow by conjugation.
This replaces 66,043,084,800 **closure** checks. The descent, solved
arrangement, coordinate bounds, high slots and actual fibre tests are
separate. [ElevenGraph](../lean/Fto/ElevenGraph.lean) checks the three
rank-eleven membership witnesses assuming agreement with the decoded
centre and edge examples.

[The first 18 blocks](results/blocks017.log) comprise 589,824 slots.
[Refinement](results/refine017.log) leaves 1,115 for the all-shapes
pass. Combined with the first ten blocks, [the next eight](results/all10-18.log)
give zero unresolved slots. The [weighted union](results/fullmass017.log)
includes the earlier comparisons. Separately, all 248 slots with 16–19
endpoint signatures [passed](results/thin19-test.log), including 35,295
pointwise checks. Run `python3 -B ../../upper/thin_slots.py` from data/upper
with the same inputs as all_blocks.py. These extra slots overlap the
consecutive blocks and are excluded from the weighted report.

[Grouped masks](UNIFORM.md#rechecking-groups-of-eight-corners) reduce
memory traffic. The concrete order and the count-preservation lemma are
checked in Lean. The measurements still rely on the external CUDA program.

## A concrete full projection in Lean

[Downhill](../lean/Fto/Downhill.lean) gives a sufficient condition for
32. Its representatives are explicit functions of the slot number. The
kernel checks the following independently of the search ranks.

* [CentreGraph](../lean/Fto/CentreGraph.lean) checks all 1,396 × 16
  centre transitions, including the change of frame on each step.
* [EdgeCodec](../lean/Fto/EdgeCodec.lean) decodes 2,956,800 edge columns.
  Three successive choices of three sites, in increasing bitmask order,
  give 220 × 84 × 20 assignments. Three signs determine the fourth by
  parity. [Unshuffle](../lean/Fto/Unshuffle.lean) and
  [EdgeLayout](../lean/Fto/EdgeLayout.lean) factor the closure check
  through adjacent swaps and parity. Recovering an assignment up to four
  independent cyclic permutations suffices.
* [ConcreteGraph.complete](../lean/Fto/ConcreteGraph.lean) covers both
  checkerboards of every reachable position. It does not assume that
  distinct slots give distinct projections. [SeedGraph.hit](../lean/Fto/SeedGraph.lean)
  checks all 27 terminal slots against the physical examples.
* [Classifier32](../lean/Fto/Classifier32.lean) defers three rank-eleven
  slots and fifteen expensive rank-ten slots. When both checkerboards are
  deferred, the [join](../lean/Fto/JoinProofRare.lean) checks 18 rows,
  81 edge lifts per row and all compatible second projections. The
  generator found 852 right entries and 40 compatible pairs. The 157
  existing direct solution tables suffice. This does not assert a uniform
  32-turn finish for each entire deferred fibre.

The remaining premises are a strictly decreasing move from each
nonterminal of rank at most nine, a 23-turn finish over the targets, and
a 32-turn finish over each nondeferred rank-ten fibre. With the external
histogram, the last obligation has 25,085,151 slots. A checked closure
alone gives no distance bound. The 23-turn step currently relies on the
reported 33 proof when used outside Lean.

The [initial search](results/blocks025.log), [refinement](results/refine025.log)
and [all-shape pass](results/all18-26.log) now clear 851,968 consecutive
slots under the external checks. [Counting overlap](results/fullmass025.log)
with prior coverage gives 66,742,070,383,848,960 of the
1,155,720,372,584,474,880 starts with both ranks at least ten.

### Rebuilding the short certificate inputs

From the repository root with the pinned dependency built in release
mode, use the matching rlib for the three extractors.

```sh
mkdir -p data/upper/rare data/upper/eleven-graph
RLIB=$(ls upper/target/release/deps/libomelettehedron-*.rlib | head -1)
for x in centre_graph rare_graph eleven_graph
do
  rustc --edition=2021 -O -C panic=abort -C lto=thin \
    -L dependency=upper/target/release/deps --extern omelettehedron="$RLIB" \
    upper/$x.rs -o data/upper/$x
done
data/upper/centre_graph | python3 -B upper/centre_graph.py > lean/Fto/CentreData.lean
data/upper/rare_graph > data/upper/rare/raw
data/upper/eleven_graph > data/upper/eleven-graph/raw
(cd data/upper && python3 -B ../../upper/rare_graph.py)
python3 -B upper/rare_slots.py > lean/Fto/RareSlots.lean
python3 -B upper/seed_graph.py > lean/Fto/SeedGraph.lean
(cd lean && lake build Fto)
```

The small shuffle literal has a generator in
[UnshuffleData](../lean/Fto/UnshuffleData.lean). These generators supply
witnesses. Their correctness is unnecessary for the Lean theorems.

## Eliminating target zero and auditing the shallow ranks

[SkipZero](../lean/Fto/SkipZero.lean) proves that a path entering
target zero from outside must meet target eight first. A start already
at zero reaches eight in one turn. Keep all 27 descent seeds and demand
23-turn finishes only for labels 1–26. No extra rank-ten work is needed.
The correspondence from target labels to the two nonzero ranges of
ring keys is checked in [Finish26](../lean/Fto/Finish26.lean).

[Reduced32](../lean/Fto/Reduced32.lean) combines this shortcut with the
concrete projection. Here is the kernel-checked breakdown for the
23-turn obligation. The 22-turn checks used for rank ten are separate.

| Rings | All shifts already covered | At most 32 shifts left per key | Other keys |
| --- | ---: | ---: | ---: |
| 1–11 | 1,758,015 | 1,135,646 | 1,171,939 |
| 12–26 | 1,628,054 | 0 | 3,915,946 |

[NonzeroKeys](../lean/Fto/NonzeroKeys.lean) retains 150 pages after
dropping 24 pages of ring zero. This discards 273,786 already verified
keys and removes the need to finish the other 95,814 on that ring.
[Tail23](../lean/Fto/Tail23.lean) uses the 13-turn anchors and ten
subgroup turns. There are at most 36,340,672 remaining individual
shift tests on these anchored keys, compared to 933,120 shifts per
key without the reduction. An extra list of keys solved in 23 can
further reduce these obligations.

The external [descent audit](results/descent.log) finds a strictly
decreasing move on all 4,102,607,604 slots of ranks 1–9. It checks
equality of the three remaining layers with the 27 targets, the
25,085,166 slots of mask0.bin and the three exceptional slots. The
[independent host check](results/check-actions.log) reconstructs all
factors of the move calculation from the physical tables, including
the order of the edge triples, reversal parity and frame orientations.
Seven choices of normalizing frame differ by a symmetry of the
destination centre pattern. Both choices map to the same projection
class after the corresponding edge transformation. See
[the reproduction steps](REPRODUCE.md#shallow-descent-audit).
These are external audits. The Lean kernel has not checked the rank file.

The [first scan](results/blocks032.log), [refinement](results/refine032.log)
and [latest all-shape batch](results/all26-33.log) pass all 1,081,344
consecutive slots through block 32. The [overlap-adjusted total](results/fullmass032.log)
is 87,916,954,143,628,800 difficult starts under the external assumptions.

## Can the 32 farthest shifts be shortened universally?

[The first search](results/tail-first.log) found no sequence of ten
arbitrary turns equal to the inverse of one of these shifts on all
60 sites, even allowing a free final rotation. [The second](results/tail-second.log)
also failed at eleven turns when appending the next B turn, for all
32 × 8 choices. They use six and 24 conjugacy representatives respectively.
This rules out a universal permutation identity of these lengths. Specific
colourings or longer pieces of the solution can still permit shortcuts.
This negative experiment is independent of the upper-bound proof.

The [generator](universal_tail.py) checks rotation closure and conjugation
on the move set. The [search](universal_tail.cpp) enumerates all prefixes
up to five turns and suffixes up to five or six. Adjacent turns of the
same face can always be combined. For a target T, a prefix U and a reverse
suffix W, the join tests U R = T W with any final rotation R. Inverse
images of eight sites, normalized by the first site, filter candidates.
Every matching bucket is searched and all 60 sites are required for a
hit. [A rotated eight-turn control](results/tail-control.log) passed.

```sh
c++ -std=c++17 -O3 upper/universal_tail.cpp -o data/upper/universal-test
for kind in control first second
do
  python3 -B upper/universal_tail.py "data/upper/tail-$kind.dat" "$kind"
  depth=5
  if test "$kind" = second; then depth=6; fi
  data/upper/universal-test "data/upper/tail-$kind.dat" "$depth"
done
```

The [alternate anchor scan](results/second13.log) instead uses two
solutions of length thirteen with corner actions differing even up to
the simultaneous six-flip. The [packed checker](../lean/Fto/Second23.lean)
plays the two shifts on distinct site labels and compares each corner
action with the other and its flipped version. A mismatch in both
comparisons suffices by `Algebra.twoWitnesses`. Of 213,916 potential
additional keys at budget 23, 213,905 admit this test. The other eleven
need extra edge checks. The numbers here describe the external scan.

[Blocks 0–40](results/blocks040.log) have now passed all stages of the
depth-ten campaign under the external assumptions. The [second stage](results/refine040.log)
left 1,637 slots for all-shape processing. In the [last batch](results/all33-41.log)
one slot needed 37 pointwise checks, all successful. The
[distinct count](results/fullmass040.log) after 1,343,488 consecutive
slots is 112,265,564,338,275,840 difficult starts.

## Verified 23-turn extension

The kernel has now checked the 213,905 corner-separated keys above.
[SecondList](../lean/Fto/SecondList.lean) replays the 107 pages and
proves uniqueness. [SecondCensus](../lean/Fto/SecondCensus.lean)
verifies their union with earlier certificates on the original
thirteen-turn pages, counting each marked lane only once.
The all-shift total is 1,971,920 on rings 1–11 and 1,628,054 on rings
12–26, or **3,599,974 of 9,609,600**. On 921,741 further keys only
the 32 exceptional offsets need checking, at most 29,495,712 individual
tests. Another 5,087,885 keys still have a general finish obligation.
The `finish32` theorem keeps descent and rank-ten coverage explicit.

To regenerate from the existing seven/new13-1-11.bin in data/upper, run
the following at the repository root. The input hashes and counts are
[recorded separately](results/second13.log).

```sh
python3 -B upper/second13.py
python3 -B upper/second_pages.py
(cd data/upper && python3 -B ../../upper/second_census.py)
(cd lean && LEAN_NUM_THREADS=1 lake build Fto)
```

[The first 49 blocks](results/blocks048.log) cover 1,605,632 consecutive
rank-ten slots after [refinement](results/refine048.log) and the
[latest all-shape pass](results/all41-49.log). [Overlap accounting](results/fullmass048.log)
gives 137,178,755,526,458,880 difficult starts, about 11.87%, conditional
on the search checks. The [packed rank comparison](results/pack-ranks.log)
matched the full CPU distance-modulo-three file using only its header
and the CUDA rank values.

## How far the retained witnesses reach at 23

[Rescoring](rescore.cu) the nine-turn return search at depth 16
reuses the same retained witnesses at both budgets. For each of the
1,679,987 partially covered keys it first checks the three recorded
22-turn counts against an intersection over the retained witnesses.
It also computes the 23-turn intersection. A key with no witness
remains completely open. A key already covered at 22 needs no further
work. The [full log](results/rescore9.log) uses solver shape IDs.
The [audited split](results/rescore9-check.log) groups these by family.

| Nonzero labels | Keys | All shifts at 22 | All shifts at 23 | Open keys at 23 | Weighted starts left at 23 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1–11 | 4,065,600 | 3,692,138 | 4,023,168 | 42,432 | 8,244,898,456 |
| 12–26 | 5,544,000 | 4,247,172 | 5,250,275 | 293,725 | 148,582,080,405 |
| Total | 9,609,600 | 7,939,310 | 9,273,443 | 336,157 | 156,826,978,861 |

The last column counts shifts with multiplicity from the projection
weights, out of 158,300,448,768,000 nonzero starts. It measures gaps in
the selected witnesses. It gives no lower bound on solution length.
The rank-nine argument needs every start covered, even if only a small
fraction is left. These GPU results remain outside Lean.

In the separate rank-ten search all [first 57 blocks](results/blocks056.log)
passed after [refinement](results/refine056.log) and the
[all-shape pass](results/all49-57.log). The [two-sided tally](results/fullmass056.log)
is 159,955,290,494,876,160 difficult starts under the external assumptions.

## Verifying packed descent in Lean

The [downhill theorem](../lean/Fto/BitDownhill.lean) now accepts one
packed comparison per centre row. Each row has 2,956,800 edge indices.
Four natural numbers encode its four binary rank digits. The
[borrow calculation](../lean/Fto/RankPlanes.lean) marks all indices
that have a lower successor. The scan also permits a high rank or one
of the 27 exact seed slots. Every other index needs a decreasing move.

[BitRoute](../lean/Fto/BitRoute.lean) proves that the same source bit
is used for every digit and every label through a list of swaps.
The test of the live range excludes padding. [EdgePlanes](../lean/Fto/EdgePlanes.lean)
builds the physical edge labels from periodic bit patterns for the
three interleavings and the four reversal signs. [StepPlanes](../lean/Fto/StepPlanes.lean)
pulls them through a turn and the centre correction. For each face,
[BitLabels](../lean/Fto/BitLabels.lean) compares all three possible
cyclic shifts, requiring one to work at all twelve edge sites.
[BitPhysical](../lean/Fto/BitPhysical.lean) then certifies a network
without any assumption on the permutation generator.

These theorems describe the checker. The 22,336 concrete transitions,
rank data and comparisons remain to be supplied. In particular the
[seven different centre witnesses](results/check-actions.log) need
attention when relating the two computations. A network that takes
a valid but different centre stabilizer may fail this specific check.

The kernel also accepts a [mixed-length criterion](../lean/Fto/MixedLemma.lean).
If one 13-turn witness leaves 32 exceptional shifts, a 14-turn
witness can cover all of them when its two relevant relative corner
rows admit every edge offset in at most nine turns. [MixedCheck](../lean/Fto/MixedCheck.lean)
tests a sufficient condition against the checked radius-nine exception
list. No new keys are counted from this criterion yet.

The first [65](results/fullmass064.log) and [73](results/fullmass072.log)
rank-ten blocks respectively cover 184,282,450,488,599,040 and
206,633,497,529,111,040 difficult starts with both ranks at least ten,
under the external checks. In [blocks 65 through 72](results/all65-73.log)
one slot needed 274 pointwise checks after refinement. All passed.

## Twenty-one reusable permutations

The centre graph uses sixteen face turns and five frame generators.
[RouteCompose](../lean/Fto/RouteCompose.lean) proves that these
**21 edge permutations** suffice for all 1,396 × 16 centre transitions.
A frame word acts by a right fold on states, so the networks for reading
successor ranks are concatenated in word order, followed by the face turn.
This uses the exact correction chosen by the Lean centre graph, avoiding
a dependence on tie-breaking in the external rank search.

[ClippedRanks](../lean/Fto/ClippedRanks.lean) takes arbitrary four-bit
values. Values greater than nine go to the deep check. The three fixed
exceptions need values at least ten. Thus the proof does not require
a trusted breadth-first search or an optimal distance for any slot.

Two concrete checks serve different purposes.

* The optional [one-transition proof](../lean/Trials/EdgeRoute.lean)
  passed the [kernel](results/edge-direct.log). For centre zero and
  internal move zero (physical move seven), it checks the choice of
  destination centre 135 and the action on **all 2,956,800 edge indices**.
  This includes all four cyclic-offset tests and a check that no output
  bit comes from padding.
* An external [first row](results/edge-row0.log) computed with the
  21 networks finds one seed, 30,720 high slots and a decreasing move
  for each of 2,926,079 other indices. [RowScan](../lean/Fto/RowScan.lean)
  permits checking the sixteen output masks separately. The numerical
  result alone does not prove the full row in Lean.

The [primitive checker](../lean/Fto/BitPrimitive.lean) and
[generator](edge_trials.py) separate binary inputs from the ordinary
build. The untrusted importer produces natural number literals. Each
input still has to pass the kernel comparisons. The [checksums](results/edge-route.sha256)
identify the run. At this checkpoint the first four frame generators
passed. Verifying the remaining networks and all rows is still in progress.

The external rank-ten pipeline has cleared the first 97 blocks, with
[initial counts](results/blocks096.log), [bounded refinement](results/refine096.log)
and the [latest all-shape pass](results/all89-97.log). The cumulative
two-sided counts under those assumptions are
[227,090,194,614,858,240](results/fullmass080.log) through block 80,
[248,583,661,525,808,640](results/fullmass088.log) through block 88 and
[271,239,853,972,354,560](results/fullmass096.log) through block 96.
The 3,178,496 slots in this prefix have different weights. The resulting
23.47% measures difficult starts, not progress through the formal proof.

## Combining 13-turn and 14-turn solutions

The [mixed census](../lean/Fto/MixedCensus.lean) uses the same ordered
list as the thirteen-turn search. A marked lane can be justified by two
13-turn solutions, or by a 13-turn solution and a 14-turn solution.
The marker is a bitwise union. Filtering the original list preserves its
order and counts a key at most once. [NonzeroCensus](../lean/Fto/NonzeroCensus.lean)
combines the two disjoint ring ranges. The library passed 5,133 jobs.
The trial on ring 6, page 1 checked 9,898 marked keys, including 2,113
from the mixed test. This is a trial on partial input, excluded from
the published aggregate pending complete lists and uniqueness checks.

The short and long native 13-turn searches leave 1,001,902 keys with
only one qualifying corner class. The [extension](key_thirteen.hpp)
tries a 14-turn solution on each of these. Two relative corner rows
must each be entirely inside the radius-nine ball. For previously unseen
keys it separately records new 14-turn solutions, keeping only witnesses
which improve the intersection of the 2,489 exceptional shifts.

Run after generating the seven and long13 inputs. The last command is
an optional trial while the extension runs, using only complete records.
The full mixed page export requires the final report.

```sh
c++ -std=c++17 -O3 upper/key_search.cpp -o data/upper/native14
cd data/upper
python3 -B ../../upper/fourteen.py
(cd fourteen && ../native14 14 1 26 --new14 8 >new14.log)
python3 -B ../../upper/mixed_census.py --trial 6 1
```

## Rank-ten checkpoint through block 112

The [105-block tally](results/fullmass104.log) reached 293,304,251,788,439,040
distinct difficult starts. The [next 8 blocks](results/all105-113.log)
included one pointwise check. All 3,702,784 slots through block 112
passed the [initial sieve](results/blocks112.log), [refinement](results/refine112.log)
or later stages. The [overlap-adjusted tally](results/fullmass112.log)
is 315,155,751,728,785,920 of 1,155,720,372,584,474,880 difficult starts
(27.27%). This is external coverage using the nine-turn return database.
The [remote plan producer](remote_plans.py) can prepare subsequent blocks
beside the CUDA worker. It checks the input digest, slot order and plan
lengths, then publishes a ready file for the existing worker. The local
copy operation validates each input before the result fetcher uses it.

## Auditing the single-side tests

The [corner product audit](corner_products.rs) acts on the 24 corner
stickers for each of 11,520 spatial corner configurations with each of
16 moves and 12 rotations. The 322,560 results agree with multiplying
by the image of solved on the right. All 26,880 endpoints in the fixed
lookup agree too. Reproduce the [report](results/audit-products.log)
with `cargo run --manifest-path upper/Cargo.toml --release --locked --bin uniform -- --check-products`.

[DeepUniform](../lean/Fto/DeepUniform.lean) proves that scattering every
listed failure into its bit suffices. Each exact survivor must have a live
bit in the intersection. False positives may be sent to refinement. A
zero result covers the fibre if the physical decoding, failure table,
routes, scatter and bit results are certified. The library passed 5,135
jobs. This theorem does not certify a particular CUDA run.

The [checkpoint audit](rank_checkpoint.py) rebuilds the saved stage
ledgers with `--recheck`. It verifies slot membership and multiplicity,
hashes each sorted pass list and open list, and recomputes the two-sided
tally. It matched the [113-block result](results/checkpoint112.log)
byte for byte on all 3,702,784 passing slot IDs. The [next group](results/all113-121.log)
included eleven pointwise checks. The [121-block tally](results/checkpoint120.log)
is 337,498,965,675,901,440 difficult starts. All 3,964,928 slots in this
prefix passed. The receipt audit is external and assumes correct plan
construction, search results and the finish database.

```sh
cd data/upper
python3 -B ../../upper/rank_checkpoint.py --until 113 --recheck
python3 -B ../../upper/rank_checkpoint.py --until 121
```

## Ten-turn returns with sixteen-turn prefixes

The [depth-sixteen search](results/orbit10-16.log) with excursions of
up to ten moves left 984,037,230,692 weighted target starts at budget 22
across all 27 labels. The [family split](results/orbit10-16-families.log)
matches the [rescore](results/rescore10.log). Recomputing the 22-turn
intersections for 1,489,955 partial keys checked 86,208,535 stored
witnesses. The [audited results](results/rescore10-check.log) at the
two budgets exclude ring zero in the total below.

| Nonzero rings | Keys | Complete at 22 | Complete at 23 | Open at 23 | Weighted starts left at 23 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1–11 | 4,065,600 | 3,774,773 | 4,047,557 | 18,043 | 305,872,744 |
| 12–26 | 5,544,000 | 4,344,779 | 5,313,142 | 230,858 | 68,904,985,125 |
| Total | 9,609,600 | 8,119,552 | 9,360,699 | 248,901 | 69,210,857,869 |

The weighted gap at 23 fell by 55.87% from the nine-turn run. This
search leaves 0.04372% of 158,300,448,768,000 nonzero starts open.
The complete-key entries at 22 are inherited from the original pass.
The rescore cannot independently replay their solutions. No lower
bound on solution length follows from a missed shift.

[FourteenTail](../lean/Fto/FourteenTail.lean) proves that a 14-turn
solution leaves at most 2,489 exceptional shifts at budget 23 and
allows multiple such solutions to cover each other's exceptions.
[ExtendedFinish](../lean/Fto/ExtendedFinish.lean) combines 13-turn
and 14-turn layers with descent and the rank-ten test. The main build
passed 5,139 jobs. A second trial on ring 12, page 0 checked 10,091
marked entries including 2,244 mixed witnesses. As with the ring 6
trial, this contributes no additional keys to the formal aggregate yet.

The [rank-ten checkpoint](results/checkpoint128.log) through block 128
uses the original nine-turn return database. The [last group](results/all121-129.log)
passed without pointwise checks. The tally is 4,227,072 slots and
358,766,021,807,654,400 distinct difficult starts, or 31.04%.

## The first deferred slot and the larger formal census

[ShortPaired](../lean/Fto/ShortPaired.lean) now proves a 23-turn solution
for every displacement of 2,484,990 distinct short-ring keys. Of these,
1,716,798 have earlier certificates and 768,192 have two sufficiently
different 13-turn witnesses. Combining the latter with the earlier
short-range and long-range work raises the total to **4,113,044 of
9,609,600** distinct nonzero keys, or 42.80%. This adds 513,070 keys
to the previous proof. The 408,671 other short-ring 13-turn anchors
require at most 13,077,472 individual shift tests. The full library
passed 5,361 jobs.

[Blocks 129–136](results/all129-137.log) left one slot above the capture
limit. Slot 707723398 has eight routes after grouping by their action
and 2,390,004 fixed pairs left by the all-shape sieve. This is the first
entry of the existing [deferred list](../lean/Fto/RareSlots.lean).
[DeepRows](../lean/Fto/DeepRows.lean) proves that the high bits of a row
must be covered by the union of its certified single-side mask and that
list. It still requires soundness of the single-side mask. In particular
the proof does not classify the whole fibre of this slot as solved.

The [three kernel trials](results/deep-trial.log) check coverage of the
high lanes on rows 0, 135 and 239. They confirm the exceptional lane is
absent from the row-239 mask. The [137-block tally](results/checkpoint136.log)
and [rank comparison](results/deep136.log) cover 245 complete rows.
The [next batch](results/all137-145.log) leaves no additional exceptions.
In the [145-block tally](results/checkpoint144.log) 4,751,359 slots passed
individually and one was deferred. The [260 complete rows](results/deep144.log)
agree with the external ranks. Including earlier direct work, the total
is 400,279,439,055,283,200 difficult starts, or 34.63%.

## Physical transition and return audits

The [21 primitive modules](../lean/Trials/Primitives.lean) all passed
the kernel. [Composition](results/edge-primitives.log) now supplies
verified networks for all 22,336 centre-dependent transitions. The
[first concrete row](../lean/Trials/RowZero.lean) checks the actual
rank digits for centres 0 and 135 and all sixteen per-move comparisons
over 2,956,800 indices. [The theorem](results/edge-row0-lean.log)
establishes local descent on row 0 for any table matching those two
rows and satisfying the three high-rank conditions. The other 1,395
row checks are separate obligations. The optional trials use binary
inputs and are outside the ordinary library build.

The [ordinary step checker](audit_anchor_steps.rs) found agreement on
317,520 legal pattern arcs, 184,320 corner moves with 24 one-bit B
inputs each, 52,488 normalizers, 276,480 corner symmetry images and
8,870,400 B rank images. See the [log](results/audit-anchor-steps.log).
The [jump checker](audit_jumps.rs) reconstructs the pullback of a
physical face turn on the twelve A sites and twelve edge positions.
It replays all 4,708,368 short returns. For long returns it checks every
stored representative together with the 24 conjugations on move names,
every configuration image, the 81 independent edge relabellings and
all 37,260 source codes. The [nine-turn table](results/audit-jumps9.log)
contains 5,086,572 representatives. The [ten-turn table](results/audit-jumps10.log)
contains 35,336,982. The audits use the pinned solver's sticker geometry.
They check the transition tables without certifying each GPU record.

The [153-block](results/checkpoint152.log) and [161-block](results/checkpoint160.log)
tallies reach 419,236,685,197,009,920 and 434,979,258,418,920,960
difficult starts respectively. The [rank-file comparison](results/deep160.log)
matched all 288 complete rows. Only the earlier listed slot is deferred.

[Row checks](scan_rows.py) now run in a pipeline with a separate
kernel reduction for each move. [Rows 1 through 10](results/row-inputs.log)
passed, in addition to the original row 0. Together they test
32,524,800 projected indices. They still need to be joined with the
remaining rows and the three high-rank checks on a common table.

Through [185 blocks](results/checkpoint184.log), 6,062,079 slots passed
and one was deferred. [All 330 complete rows](results/deep184.log)
matched the rank file, with no unlisted residual. This accounts for
495,307,258,496,893,440 difficult starts under the external checks.

The [mixed join](../lean/Fto/MixedJoin.lean) takes two disjoint
families of verified pages, including the earlier pairs within the
selected entries. It proves a total of 3,344,852 plus the two selected
counts, with at most 32 exceptional shifts per unselected 13-turn key.
Its [build](results/mixed-join.log) leaves the concrete page checks
as separate tasks.

[CUDA primitive checks](results/audit-q8.log) passed for the 11,880
ordered four-site choices, all 256 possible values on two backgrounds,
all 369,600 ranks, all 354,816,000 corner mask bits and the padding.
The [relative table audit](results/relative-audit.log) checked the
132,710,400 relative corner products by composition of the B-site
permutations reconstructed from sticker moves. It also verified the
A-only shell distances by checking descent and the one-step distance
inequality on all 7,464,960 arcs. The per-slot GPU intersections still
rely on the running code.

[201 completed blocks](results/checkpoint200.log) account for
533,927,302,464,821,760 of the 1,155,720,372,584,474,880 difficult
starts under the external checks. The [comparison](results/deep200.log)
matched all 360 complete rows with one listed residual.

## Matching the published trapezoid condition

[Trapezoid.lean](../lean/Fto/Trapezoid.lean) implements the entrance
condition from [sections 2 and 5 of the 33-move proof](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0).
The kernel checks that the four A hexagons partition the 24 relevant
sites and are monochromatic when solved. Each B turn cuts three
hexagons. On each cut, the three moving and three stationary sites
must be separately monochromatic. The rule permits every A turn.

All 27 representative words obey this rule. Prefixing independent A
turns realises the 81 edge relabellings. The prefix preserves the A
sticker colours, so each subsequent cut test has the same answer.
The resulting words witness membership with exact edge identities
and exact A-centre colours. Transport to a suitable frame and back
uses the existing physical symmetry lemmas. This proves the direction
of inclusion needed to use the published computation. No identification
by cardinalities alone is needed.

[The build](results/trapezoid-lean.log) checks the conditional theorem
`Trapezoid.finish`. Its explicit `PhaseTwo` premise asks that every
reachable framed configuration matching this domain have a solution
of at most 23 moves. The solution may use unrestricted moves. The
independent Lean route via `Finish26` is still under development.

The [217-block checkpoint](results/checkpoint216.log) covers
571,047,091,879,749,120 difficult starts under the external checks.
[All 389 complete rows](results/deep216.log) agree with the rank file.

## Physical coverage of the fixed corner columns

[Frames](../lean/Fto/Frames.lean) proves reachability of all twelve
rotated solved frames by explicit words. Their lengths have no role in
the solution bound. [DeepDecode](../lean/Fto/DeepDecode.lean) then
reconstructs an actual completion from the opposite colouring, inverse
corner permutation and edge lift. [CornerSpan](../lean/Fto/CornerSpan.lean)
checks all 11,520 shell permutations against the 960 plan columns
composed with the twelve frame pullbacks. [DeepLayout](../lean/Fto/DeepLayout.lean)
checks both inverses and composition of position and colour actions.

The [table theorem](../lean/Fto/DeepTable.lean) closes a supplied list
of failures under these rotations by construction. Its decoder has no
remaining reachability or corner-span premise. [DeepShort](../lean/Fto/DeepShort.lean)
allows the smaller union on the first sieve and any 22-turn database
entry for refinement. The [build](results/decode-lean.log) does not
check membership of the actual failure list, the entrance routes,
per-slot mask intersections or pointwise solutions.

The [CPU sample](results/sample32.log) reconstructed 133 cases over
the first 32 GPU blocks. The counts agreed for 64 zeros, 64 positive
controls and five missing routes. Through [225 blocks](results/checkpoint224.log)
7,372,798 slots passed, accounting for 588,034,763,272,558,080 difficult
starts. Both open slots, 707723398 and 1159230929, occur in the
[deferred list](results/deep224.log).

## Independent coverage above half the nonzero keys

The [long-ring search](results/long13-new13.log) found 1,549,938 new
keys. For 956,707 the [paired pages](../lean/Fto/Long13List.lean) give
two short enough solutions with different corner actions even after
allowing the simultaneous flip. The [merged list](../lean/Fto/LongMerge.lean)
proves disjointness from the 1,628,054 earlier nonzero long keys.
A single 13-turn solution suffices away from 32 exceptional shifts.

[PairedCensus.allSolved](../lean/Fto/PairedCensus.lean) proves that
**5,069,751 distinct nonzero keys** have every shift covered at 23.
This includes 2,484,990 from the first eleven rings and 2,584,761 from
the remaining fifteen. Of the 4,539,849 other keys, 1,001,902 already
have a checked first anchor. There are at most 32,060,864 exceptional
shift tests on those keys. The remaining 3,537,947 keys lie outside
these catalogues. This count uses the 9,609,600 unweighted keys. The
[build](results/paired-census.log) checks both the count and the
conditional implication to 32.

[RouteAction](../lean/Fto/RouteAction.lean) gives a way to check an
entrance word without iterating over arbitrary B colours and corners.
For a chosen symmetry and lift it suffices to check the source sites
of the 24 ring stickers and the tip and colour maps. Matching the two
stickers at each tip determines the entire corner action. The third
site reads the B colour and recovers the key from the route's gather.
[StartFacts](../lean/Fto/StartFacts.lean) shows that the inverse corner
read is exact whenever the starting state is legal. Supplying the
actual words and those finite checks is a separate obligation.

The [249-block checkpoint](results/checkpoint248.log) accounts for
637,375,305,359,116,800 difficult starts, leaving 518,345,067,225,358,080.
[449 complete rows](results/deep248.log) matched with two deferred slots.

## Physical entrance certificates

[Slot31.allRoutes](../lean/Fto/Slot31.lean) proves the entrance
condition for the first twenty-gather plan. The kernel checks all
1,620 word and lift combinations. Each result holds for every legal
corner arrangement and opposite centre colouring. For reflections the
second corner sticker is read at the opposite tip of the same corner.
[RouteAction.pullOther](../lean/Fto/RouteAction.lean) transports that
pairing through every legal starting pullback. The
[build](results/route-full.log) checks the plan relative to an arbitrary
corner table. The complete-key condition and the empty intersection
are still required even for this slot.

[Header reconstruction](audit_headers.py) independently orders the
balanced colourings and uses the native symmetry action to reconstruct
the 78,975 and 170,783 failure sets from the database flags. All
8,870,400 symmetry images and all 960 fixed columns agreed. The
[first 281 short plans and 36 all-shape batches](results/headers280.log)
match those headers exactly. These tests do not establish the flags
or the output of each GPU intersection.

## Removing the 81-fold repetition in the entrance proofs

[RouteClass.enters](../lean/Fto/RouteClass.lean) requires a projection
trace to a selected template and the B-centre gather for one word.
The trace remains valid after changing any of the four edge trits.
To track which sites were read, replace all forgotten labels by a
corner colour before normalizing. Every symmetry preserves its label
type. No edge or selected centre of the result can have been read
from a forgotten site. This forces a class-preserving normalization.
[The tip lemma](../lean/Fto/RouteTips.lean) transports both corner
stickers under these symmetries, including reflections.

The [compact slot 31 proof](../lean/Fto/Fast31.lean) took 2.5 seconds
after the 7.8-second common table, compared with 304 seconds for the
explicit lift checks in the same session. Machine load varied.
[Lean checked](results/compact.log) that the two plans and normalizer
tables agree definitionally. Both methods still need finish and
intersection certificates.

A [standalone Rust checker](route_audit.rs) replays ten-turn words
against a dictionary generated from the native move and symmetry
tables. The [first replay](results/route-audit.log) checked 626,615
short-route and 11,722 all-shape gathers. This covers the specified
plan files only. See the [reproduction guide](REPRODUCE.md).

At [329 blocks](results/checkpoint328.log) the cumulative external
comparison accounts for 787,495,635,705,761,280 difficult starts.
[All 603 complete rows](results/deep328.log) matched. Both outstanding
slots are among the fifteen deferred rank-ten representatives.

## Eight-corner summaries

[FoldEight](../lean/Fto/FoldEight.lean) proves that a set bit in a
32-bit mask leaves its byte marked in the summary. The summary remains
marked after intersection if the same corner survives every gather.
Thus the four-bit gate for that word cannot skip a survivor.
[GroupedSieve](../lean/Fto/GroupedSieve.lean) proves bit equality and
equality of survivor counts with the ungrouped scan after reordering.
It also covers the unconditional exact scan of plans with up to eight
gathers. The [column permutation](../lean/Fto/Q8Order.lean) comes from
the CUDA source. To regenerate it from the repository root, run

```sh
python3 -B upper/q8_order.py >lean/Fto/Q8Order.lean
```

The [build](results/grouped-lean.log) checks the implication from
a correct scatter and empty scan to the 32-turn bound for that fibre
given its routes and complete-key certificates. Evaluating the actual
intersection results still requires external computation.

At [361 blocks](results/checkpoint360.log) the external comparison
accounts for 839,631,607,847,470,080 difficult starts. The first
[664 complete rows](results/deep360.log) matched the rank table with
three deferred slots, all on the existing exception list.

## From physical stickers to the grouped scan

[StickerBridge](../lean/Fto/StickerBridge.lean) proves that reachability
bounds agree in the 72-sticker and 60-site models. The 16 face turns
commute with projection and rendering. Of the 24 proper rotations of
solved, twelve are excluded by the alternating face classes. The Lean
proof checks the relation between the tables. The [generator](sticker_bridge.py)
supplies the octahedral geometry. The phase-two transfer is conditional
on 23-turn solutions from all required sticker configurations.

[BuildScatter](../lean/Fto/BuildScatter.lean) proves that packing the
failure bitmap and pulling back the corner permutations marks every
required bit. Repeated entries and key collisions can only add bits.
[ScanFibre](../lean/Fto/ScanFibre.lean) uses the grouped count to prove
a capture exhaustive whenever it lists that many distinct actual hits.
Only rows obtainable by scattering a failure need to occur in the scan.
Its three cases are an empty short capture, refined short captures and
all-shape captures with a possible pointwise fallback. See the
[build](results/physical-replay.log) for the axiom reports.

These results leave the actual finite scan, list membership and
refinement tests to be supplied, along with the route and finish data.

## Reconstructing the complete keys

The [depth-12 rehearsal](results/stage12.log) reproduced both the
original counts and retained partial scores byte for byte. A separate
traversal recovered 4,993,962 words. The Rust verifier replayed them
and CUDA rescored the corresponding keys. Of 9,979,200 unweighted keys
including ring zero, 2,896,916 were complete, 937,174 had some coverage
and 6,145,110 lacked an anchor. The depth-16 census used for the slot
tests needs its own run.

The first [three route files](results/route2.txt) account for
[1,281,948 checked words](results/bind2.log). The
[sample comparison](results/sample-bind.log) recomputes the selection
for the first 32 blocks on a second host. See the
[reproduction guide](REPRODUCE.md) for the scope of each check.

## Choosing an entrance separately for each position

[Flexible](../lean/Fto/Flexible.lean) proves that a position can use any
entrance and any covering reference for its shift, provided the entrance
length, subgroup radius and reference solution length sum to at most
the chosen bound. Each reference can have a different radius. A set bit
in the intersection means this test has supplied no certificate yet.
At 32, a residual may instead use a shallow descent on the opposite face
class, or a separately certified deep slot. Those deep certificates must
be independent of this fallback, preventing circular use.

Of the [36,463 residual positions](results/pointwise417.log) from the
first 417 blocks, switching face classes provided [36,130 checked
entrances](results/both417-native.log) of six to nine turns. Each needs
the separate 23-turn terminal bound. The other [333 positions](results/both417-check.log)
have [kernel-checked words](../lean/Fto/Pointwise.lean) of 21 to 27 moves.
These are a more economical way to handle the pointwise part of the
same blocks. They add no new slots to the census.

[CheckedFibre](../lean/Fto/CheckedFibre.lean) connects the grouped
comparison and refinement masks with a conditional theorem on the 72
stickers. [The build](results/flex-verified.log) checks this implication.
The inputs to that implication still include the physical networks,
all rank rows, terminal coverage and the actual deep-slot certificates.
The [lift audit](results/audit-lift.log) cross-checks the coordinate
correspondence outside Lean.

## Checked 13-turn and 14-turn alternatives

[MixedVerified](../lean/Fto/MixedVerified.lean) combines the earlier
13-turn pairs and the new alternatives into one list with a proof of
distinctness. It proves a 23-move finish at every shift of 6,023,358
nonzero keys out of 9,609,600. The earlier 5,069,751 keys are included.
The [input tally](results/mixed-pages.log) adds 398,298 short-family
keys and 555,309 long-family keys. The [Lean build](results/mixed-final.log)
checks all 251 pages and the combined theorem.

The two 13-turn catalogues contain 10,373 and 37,922 keys respectively
without a complete certificate. For each such key only 32 shifts can
remain, so the number of shifts needing another proof on those lists
is at most 1,545,440. This is down from the previous limit of 32,060,864.
The other 3,537,947 keys outside the lists have a separate obligation.
These are counts of keys and shifts, with no weighting by physical orbits.

At [449 blocks](results/checkpoint448.log) the external rank-ten
comparison accepted 14,712,829 slots. The [row audit](results/deep448.log)
matched all 831 complete rows, with only the same three deferred slots.
The two-sided tally is 969,854,855,381,452,800 of 1,155,720,372,584,474,880
difficult starts. [Replaying the opposite entrances](results/both449-audit.log)
left just 337 individual solutions, checked on native sites. The Lean
pointwise module currently handles the first 333.

The [route receipts](results/routes417.txt) bind [270,406,300 physical
entrance words](results/routes417.log) to the plan files through 417 blocks.
The [independent CPU sample](results/samples448.log) includes 1,811 checks
through 448 blocks. Twenty sampled slots lacked a short-family route and
are handled separately. The sample is a cross-check on the CUDA comparison.

## Second check of every shallow descent

[The native CPU scan](native_descent.cpp) reads the moves, centre
witnesses, edge decoder and 27 seeds from Lean sources. It bypasses
the solver's cover.bin and the GPU successor code. For each of the 16
moves and 288 frame words it checks the induced permutation of 2,956,800
edge indices. Each of the 1,396 centre rows then uses its actual Lean
frame word, including the seven transitions with a different valid
choice of frame in the CUDA run. [All 4,102,607,604 positive shallow
slots](results/native-rank.log) have a strictly decreasing physical
turn. This is an exhaustive external result. The separate Lean kernel
checks still need to be assembled into one verified rank table.

The [joint rank table](UNIFORM_MASS.md#how-much-does-choosing-the-better-face-class-save)
quantifies the benefit of either face class. At [481 blocks](results/checkpoint480.log)
15,761,404 slots passed and the four deferred slots are in the fixed
rare list. [All 891 completed rows](results/deep480.log) agree.
Testing [every slot with at most 15 route signatures](results/thin15-run.log)
separately left exactly the 15 deferred rank-ten slots. The additional
test is not added to the cumulative counts.

## Depth-16 witnesses and variable phase lengths

[The second GPU run](results/stage16.log) matched both frozen count files.
It recovered 160,324,319 words for 9,979,200 keys. A CPU verifier checked
each endpoint and a separate CUDA pass recomputed the shift coverage.
There were 8,298,487 keys with every shift covered at 22, 1,679,987 partial
keys and 726 without a witness. The full count includes 1,745,793 keys
covered by a word of length at most 11 and the shell diameter of 11.
[A local CPU replay](results/trace16-local.log) matched the downloaded word
file and all seven inputs, then verified every endpoint again.

For the first 481 blocks, [two-sided replay](results/choice481.log)
compares the first qualifying ten-turn entrance with a recorded opposite
entrance when one exists. It chooses the cheapest retained reference for
each request, charges the actual subgroup distance and breaks ties in
favour of the first entrance. Each of the 36,802 distinct residual starts
has a physical solution. Switching sides improved 33,758 words, saving
98,315 moves in total against this particular baseline. This comparison
does not minimize over every possible entrance.

Only 167 words used all 32 moves. [Separate searches](results/tight481.log)
replaced those with 21–27 moves each. [The Lean theorem](../lean/Fto/FlexibleLimit.lean)
now proves at most 31 moves for every represented state. [Archive replay](results/flexible481.log)
cross-checks all 39,132 input rows including repetitions against the
36,802 packed lanes, independently of the solver and the published
23-turn result. The scope is the pointwise residual list through 481
blocks. Completeness of the upstream sieve remains an external check.

The separate [513-block census](results/checkpoint512.log) covers
1,043,121,760,646,169,600 of 1,155,720,372,584,474,880 two-sided deep
starts under the external checks. All [951 complete rows](results/deep512.log)
matched with only four listed exceptions. [The next 96 residual starts](results/both513-audit.log)
all have an opposite entrance of length at most nine.

## A first 31-turn result and the 561-block checkpoint

[Certified.solved31](../lean/Fto/Certified31.lean) gives a 31-turn
bound on the original 157,254 representatives and their symmetry images.
[The analysis of 31](THIRTY_ONE.md) separates this theorem from the
random pilot and the timing estimates. This is a subset result. The
global rank-ten comparison still uses a 32-turn budget.

At [561 blocks](results/checkpoint560.log), 18,382,844 slots passed
and all four unresolved slots appear on the fixed deferred list.
[All 1,041 complete rows](results/deep560.log) matched. The measured
two-sided union is 1,084,860,099,842,135,040 of 1,155,720,372,584,474,880
difficult starts under the external checks. The [earlier opposite-side
audit](results/both545-audit.log) reaches 545 blocks.
