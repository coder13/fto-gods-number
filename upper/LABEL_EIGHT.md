# A 22-turn finish for every lift of label 8

The [global upper bound](STATUS.md) is still **32 face turns**. We found
a complete 22-turn finish for one of the 27 projection labels, including
every choice of the edges, opposite centres and corners that the
projection forgets. The result uses an external search and a Lean
proof of the reduction. A start on either checkerboard that can reach
this label in seven, eight or nine turns has a solution in at most 29,
30 or 31 turns respectively.

## Why a label helps

The earlier [shape 1 result](REPAIR.md#a-complete-22-turn-finish-test-on-shape-1)
covers three of the 81 possible edge labellings at every short target.
Different paths can bring back different triples. Label 8 covers all 81
at once. One path to that label works for every completion of the starting
projection, although the final moves may depend on the completion.

A **label** is a symmetry class in the projection used by the Lean model.
A **shape** indexes a table in the solver. Label 8 is the class of the
solved state after native move 7 on the first checkerboard. It includes
parts of eleven solver shapes. The [mapping audit](results/repair/choice-audit.log)
compared all 447,120 labelled patterns against the 288 frame changes
of the 27 native representatives. All 52,488 choices of normalization
on the 37,260 solver representatives give consistent labels.

Label 8 contains 96 raw projections. Each has 81 edge lifts, 369,600
opposite-centre colourings and 11,520 choices of corners in a spatial
frame. Dividing by the twelve frames gives **2,759,049,216,000** positions
in the fixed-corner convention. The [lift audit](results/repair/eight-audit.log)
matches all 7,776 patterns and tests the transport of individual lifts,
coordinate lines and the full set of lifts.

## How the finish was checked

We used the [same 160,324,319 reference words](REPAIR.md#reproduction)
as before. A word of length at most 16 can be used if the moves to reach
it and the word together fit in 22. The starting symmetry and four
subgroup generators are handled by the existing repair code.

| First successful check | Weighted positions |
|---|---:|
| Keys previously marked complete, checked again for all three selected offsets | 2,508,177,346,560 |
| Direct solutions at other keys | 243,703,909,336 |
| Alternate normalizations or detours | 7,167,960,104 |
| **Total** | **2,759,049,216,000** |

The [extractor](label_front.cpp) recomputed the 81-bit miss masks at all
incomplete keys and checked the totals against the saved count table.
A [separate pass](results/repair/eight-zeros.log) used three bits and
checked the entries at every complete key. The three offsets selected
per shape have total weight 648. A shape contributes weight 8 or 24
per offset. The first table uses weights. The following one counts
rows of the actual repair files before weighting.

| Longest detour tried | Rows still unresolved |
|---|---:|
| Before repairs | 374,265,585 |
| 5 | 5,890 |
| 7 | 139 |
| 8 | 22 |
| 9 | 4 |
| 10 | **0** |

The [search](label_repair.cpp) allowed the other normalizations, moves
between target patterns, short excursions and up to one longer excursion.
Every detour is part of the 22 turns. The [Rust replay](repair_replay.rs)
checked 374,265,446 successful rows through depth seven on physical
stickers. The [sparse replay](results/repair/eight.tsv.gz) starts again
after depth five and covers all 5,890 of those rows, including the final
139. These replays overlap on 5,751 rows. The [reconciliation](label_verify.py)
also checks every depth-three subtotal against the earlier independent
[GPU run](results/repair/third.log).

[Lean](../lean/Fto/LabelEightTail.lean) verifies the 5,890 explicit words
and their symmetry images unconditionally. Their lengths are 19 (5),
20 (30), 21 (349) and 22 (5,506). The [entrance theorem](../lean/Fto/LabelEight.lean)
proves the reduction for either face class, including uniqueness of the
edge variant. Its two external inputs are the validity of the reference
words and coverage by the search through depth five together with the
identification of the remaining positions with that list. The saved
summaries alone do not prove these inputs.

## Effect on both face classes

The [joint census](results/repair/eight-join.log) uses the same two face
classes, edge orbits and multiplicities as the [earlier count](CORNER_TAIL.md#choosing-the-face-class-and-the-edge-labelling).
These are shortest paths to a trapezoid. The one-side increases remove
overlap with the earlier shape 1 shortcut.

| Entrance length | Projections reaching label 8 | Additional one-side positions | Move bound |
|---:|---:|---:|---:|
| 7 | 1,029,191,292 | 28,358,832,368,756,736,000 | 29 |
| 8 | 9,793,978,008 | 265,488,041,066,637,312,000 | 30 |
| 9 | 46,777,659,300 | 1,142,783,030,056,808,448,000 | 31 |

When both ranks are at least nine, 8,546,949,121,628,460,337,920
positions remain. Using either side, the shortcut covers
2,603,991,841,288,744,838,400 of them, up from 1,573,321,555,478,491,257,600.
The difference of **1,030,670,285,810,253,580,800** measures the reach of
this particular shortcut. Other methods can already solve many of these
positions. The [conditional count](../lean/Fto/ClippedEight.lean) reduces
the maximum outside 31 to 5,411,031,617,905,078,434.

## Choosing among nine-turn routes

We counted which of the eleven short labels a shortest path can reach.
For a set U of short labels let F(U) count rank-nine starts whose
available short labels all lie in U. This includes starts with no short
option. The [2,048 subset totals](results/repair/choice.log) have endpoints
F(∅) = 56,215,569,576 and F(all) = 563,400,143,844. Subset inversion
reconstructs a nonnegative count for each exact set of choices. Each
single-label marginal matches the [earlier census](results/repair/terminal.log).

For label j let q be its number of raw projections and m the weighted
number of remaining misses. We computed m from the [offset map](results/repair/choice-offsets.log)
and the depth-three counts, removing solver shape 1 and then the remainder
of label 8. The latter removes 10,718,344 weighted misses.

Take one start with a route to j. Following a fixed entrance word maps
its completions injectively to completions of one target. Every completion
needing more than 31 maps to one needing more than 22. Changing frame maps
these again into **each** of the q targets. As the search leaves at most
12m misses over those targets in spatial frames, at most 12m/q completions
of the start can be too far. This remains true if the observed search
misses have unequal counts across the q targets.

Visit labels in increasing order of m/q. Removing j from the current U
assigns F(U) − F(U ∖ {j}) starts to that label. The independent check
assigns each exact set of choices to its cheapest member and obtains
the same totals.

| Label | q | Weighted misses m | Starts assigned |
|---:|---:|---:|---:|
| 8 | 96 | 0 | 46,777,659,300 |
| 7 | 288 | 355,774,224 | 115,112,856,384 |
| 4 | 288 | 393,076,872 | 85,651,984,740 |
| 2 | 288 | 452,136,168 | 67,036,947,816 |
| 1 | 288 | 873,794,832 | 61,576,749,696 |
| 9 | 288 | 876,641,304 | 43,019,189,712 |
| 19 | 96 | 538,542,936 | 11,999,509,584 |
| 5 | 96 | 549,356,736 | 11,437,625,760 |
| 3 | 288 | 2,019,931,440 | 28,570,446,264 |
| 10 | 288 | 2,032,630,584 | 20,766,010,836 |
| 6 | 288 | 2,036,352,024 | 15,235,594,176 |
| **Total** | **2,592** | **10,128,237,120** | **507,184,574,268** |

For the first class in the [two-sided calculation](CORNER_TAIL.md#counting-the-possible-exceptions),
the charge including the diagonal drops from 1,746,841,921,484,132,490
to 1,269,553,619,378,794,578. For the opposite side excluding the
diagonal, the earlier clipped count is smaller and we retain it.
The maximum outside 31 falls to **4,933,743,315,799,740,522**.
[Lean](../lean/Fto/LabelChoice.lean) proves the first-choice rule.
The [numerical specialization](../lean/Fto/ClippedChoice.lean) multiplies
the raw charge by 288 to match the existing spatial and symmetry scale
of 3,456. The counts, physical transport and partition are hypotheses.

## Trying every normalization

Some solver patterns have several equivalent ways to look up a finish
in the reference table. A single successful lookup suffices. The
[CPU pass](normalize_long.cpp) groups centre keys into symmetry orbits.
When any key in an orbit is complete, all shifts there have a solution.
Otherwise we compute the 81-bit masks for each corner, reindex the edges
and corners for every normalization and intersect the masks. For surviving
bits, undoing the corner-dependent change of centre frame gives a histogram
of misses at physical bases. The tails must decrease or stay equal at
every threshold.

We tested against the scalar lookup at eight corners per retained key
and independently recounted 33 physical bases per shape, including
one attaining the maximum. Shape 1 at 22 turns reproduced the control
count of 81,742,546. The [eight long shapes](results/repair/choice-normalize.log)
with multiple normalizations reduce the total over all long shapes from
1,316,089,492,806 to 1,279,904,675,295 weighted misses. The peak falls
from 503 to 462. These checks still rely on the original direct count
table and frame transformations.

The [21-turn check](results/repair/choice-21.log) on short shapes 1, 10
and 19 lowers the weighted total for that family from 2,660,541,035,864
to 2,580,084,422,288. The worst base now has 804 misses on shape 4,
down from 909 on shape 10. The other short shapes each have a single
normalization. For each fixed choice of edges and centres, this gives
at least **10,716 of 11,520** corner arrangements solvable in 31, given
the short-entrance data, the separate 29-turn catalogue for both sides at
short distance eleven and the physical interpretation of these counts.
For a base with a nine-turn long entrance the corresponding minimum
is **11,058**. The Lean proofs of these two implications are
[perBase31](../lean/Fto/Normalized.lean) and
[perLong31](../lean/Fto/ClippedChoice.lean).

## Updated conditional counts

The [29 and 30 calculations](results/repair/choice-limits.log) use the
improved 21-turn histogram. At 30 we also deduct the remaining label 8
misses from the short 22-turn total. The [31 calculation](results/repair/choice-result.log)
combines the full label, the choice of label and both normalization passes.
We use exact rational charges and round the percentages down.

| Budget | Earlier minimum within | New minimum within | Maximum outside |
|---:|---:|---:|---:|
| 29 | 88.68819373% | 88.69621577% | 3,550,307,627,109,159,017,337 |
| 30 | 98.51315923% | 98.55424487% | 454,084,698,540,506,253,811 |
| 31 | 99.98239699% | 99.98477227% | 4,782,743,065,920,061,166 |

These are upper limits on potential exceptions. They do not identify
any position requiring 32 or measure the fraction of the proof completed.
The largest contribution at 31 comes from rank-nine starts with only
long destinations at nine turns. Their two charges sum to about 61.4%
of the remaining upper estimate. Closing more short labels alone leaves
that term in place. A useful next test is to compare the nine-turn route
and alternative ten-turn routes **on the same completions**, preserving
the shared edges and both centre frames.

## Reproduction

From the repository root, the [summary check](label_check.sh) uses
only the checked-in files, Python 3 with assertions enabled and the
repository's Lean toolchain. It replays the 5,890 words in two physical
encodings, compares all generated modules byte for byte and asks Lean
to check the proofs. This is the fast check. It does not repeat the
frontier search, the projection census or the verification of the
reference database.

```sh
bash upper/label_check.sh
```

For a full recomputation use the [repair inputs](REPAIR.md#reproduction),
[short distances and centre maps](CORNER_TAIL.md#reproduction) and
the rebuilt Rust tools including `audit-lift`. Use Linux, a C++17
compiler with OpenMP, Python with NumPy, and enough space for the
frontiers and ordered traces. The [search script](label_run.sh) expects
the existing tables in `data/upper`, including `shape-one.bin` and
`trace16/words.bin`. The new stages run on the CPU. The original
third-turn comparison and other prior histograms are separate inputs.

```sh
set -eu
repo=$PWD
u=$repo/upper
cd data/upper
bash "$u/label_run.sh" label-run
out=$PWD/label-run
w=trace16/words.bin
db=open-orbit9-repeat-away-counts16-96.bin
export OMP_NUM_THREADS=11
c++ -O3 -march=native -std=c++17 -fopenmp "$u/normalize_long.cpp" -o "$out/normalize"
"$out/normalize" "$w" "$db" centres.bin 22 1 21 25 26 24 14 15 16 22 >"$out/choice-normalize.log"
"$out/normalize" "$w" score21.bin centres.bin 21 1 10 19 >"$out/choice-21.log"
./audit-lift --all-labels "$out/labels.bin" >"$out/choice-audit.log"
cd "$repo"
"$out/lifts" --all-labels "$out/labels.bin" >>"$out/choice-audit.log"
c++ -O3 -march=native -std=c++17 -pthread "$u/terminal_load.cpp" -o "$out/choose"
"$out/choose" data/upper/ranks.bin 9 >"$out/raw.log"
grep '^choice ' "$out/raw.log" >"$out/choice.log"
for name in priority lifts liftjoin liftjoin-audit long-centres short-centres short \
            terminal r10 score21 nineteen twenty; do
    cp "$u/results/repair/$name.log" "$out/"
done
python3 -B upper/corner_tail.py "$out" --label-eight --lean "$out/ClippedEight.lean"
python3 -B upper/label_choice.py "$out" --anchors data/upper/anchors.bin --with-21 --lean "$out/ClippedChoice.lean"
python3 -B upper/tail_budget.py "$out" --normalized --lean "$out/Normalized.lean"
for name in ClippedEight ClippedChoice Normalized; do
    cmp "$out/$name.lean" "lean/Fto/$name.lean"
done
```
