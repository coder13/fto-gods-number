# Testing a whole centre row with three examples

Consider scrambles that use only the four A faces at each end, with
at most eight unrestricted turns in between. Give both ends unlimited
length. **For every aligned edge arrangement and every first centre
row there is a second centre row these scrambles cannot produce.**
Three particular second rows suffice to exhibit such a gap in every
case. This includes edge arrangements with nonunique alignments.

This is a limitation of a particular search strategy. A missing row
could still have many solutions through 23 turns with another split.
We credit no new solved families or improvement to the lower bound.

## The key for equal ends

A consists of faces 0, 1, 2 and 5. B consists of the other four.
Use the [two-factor description](global-checker-cells.md) of each
checkerboard subgroup. For A we have a corner group G of order
11,520 with action V on B centre sites, and 81 independent rotations
of edge triples coupled to the A centres. The latter fix solved
centre colours. Use right actions throughout.

Fix an edge alignment and write m for an aligned middle. Let t be
its corner action and v its B site permutation. Starting with corner
action c and finishing with b gives visible corner action y = c t b.
Undo V(y) on the second centre row. With S the solved B colours,
the result is

    S V(c) v V(b) V(y)⁻¹ = S V(c) q V(c)⁻¹,     q = v V(t)⁻¹.

The aligned first centre row X is simply the A colours of the aligned
middle. The aligned edge and X are independent of c. The set of
possible normalized second rows depends only on the conjugacy orbit
of q under V(G). A relabelling ρ with S γ = ρ S and γ in V(G) sends
an attainable row Y to ρ Y γ⁻¹ by replacing V(c) with γ V(c).
There are twelve such γ. This change of sites matters, even for
a row whose four colours all occur three times.

## A table shared by every edge arrangement

The [fixed-point count](global_checker_same.py) gives 21,650 templates
among the 239,500,800 even permutations q. For each element of V(G),
count the even permutations commuting with it. For cycle multiplicities
aᵢ the unrestricted centralizer size is the product of i^aᵢ aᵢ!.
Halve this if it contains an odd permutation, which happens for an
even cycle or two odd cycles of equal length. Averaging gives the
number of templates.

The twelve relabellings partition the 369,600 balanced Y rows into
31,192 columns. Besides the identity, three elements fix 1,280 rows
each and eight fix 108 each. The count follows by assigning one
colour per cycle and propagating it around the cycle under ρ.

The [native builder](global_checker_same.cpp) uses one bit for each
template and column, padded to 64-bit chunks. It needs 84,521,600
bytes for those bits plus 479,001,600 and 33,554,432 bytes for the
two lookup arrays. It enumerates every even permutation. The first
ten images determine the final two by parity. It also checks all
648 even lifts of each representative Y in the reverse direction.
For each column the reverse and forward lists agree exactly.

| Quantity | Minimum | Median | Maximum |
|---|---:|---:|---:|
| Distinct labelled Y rows hit by a template | 1 | 11,016 | 11,454 |
| Eligible templates for a column | 51 | 621 | 648 |

At least 33 distinct templates are necessary to cover one full row
of 369,600 choices. The [full scan](global_checker_same_scan.cpp)
groups middles by aligned edge and X, removes duplicate templates
and takes bitwise unions. At this stage it restricts to free edge
alignments. The coverage here ignores *all* outer move costs.

| Free alignments only | Through 7 | Through 8 |
|---|---:|---:|
| Middles, including symmetry copies | 15,957,528 | 207,835,152 |
| Distinct templates summed across groups | 14,439,938 | 184,478,127 |
| Nonempty groups | 7,560,515 | 76,153,413 |
| Groups with at least 33 templates | 21,051 | 323,523 |
| Largest union of second rows | 184,129 | 313,393 |
| Complete groups | 0 | 0 |

## Skipping the table and including all ties

We can establish the obstruction much more cheaply. Use the five
columns with fewest eligible templates, breaking ties by column
index. For each chosen Y, generate all 648 even p with S p = Y.
Mark every conjugate under V(G) of these p, skipping previously
marked orbits. The [probe program](global_checker_same_probes.cpp)
uses a byte per even permutation, indexed by the first ten images.

Track p = V(t)⁻¹ v as a middle grows. Appending a move with corner
action a and B permutation w changes p to V(a)⁻¹ p w. This p is
conjugate to q by V(t), so one byte suffices to test all five
columns. A right A trit leaves the B sites and corners unchanged.
Every free frame r satisfies r on B = V(r on corners), checked on
all twelve frames. Thus adding a final frame does not change q.
We can skip edge alignment entirely for a middle missing every probe.

For each hit, try **every** aligning combination of right trit and
frame leading to the chosen edge representative up to left trits.
Each gives one X. Mark the hit on that row. The number of such
alignments is 1, 3, 9 or 81. The [edge census](global-checker-limits.md)
has 3,584 edge classes. Together with 369,600 choices of X this gives
1,324,646,400 rows to test. A row without any hit has mask zero.
We count rows in this coordinate system, including all X at an
ambiguous edge. The coordinates do not define disjoint families
modulo every symmetry.

A shortest middle has a singleton B turn at each boundary after
absorbing A turns into the ends. Combine successive turns of one face
and order commuting opposite turns. The empty middle and the eight
single turns are separate cases. For a longer middle, simultaneous
rotations act freely on the first two noncommuting faces. If the
second axis contains two turns, re-sort that pair under each rotation
before choosing the least leading faces. Otherwise the two spellings
can generate duplicates. The full scan also runs without the leading
rotation shortcut. We check the middle counts against the
[normal-form recurrence](global-checker-limits.md).

| Target, in native B site order | Through 7 | Through 8 |
|---|---:|---:|
| Solved, `000111222333` | 570,164 | 4,454,976 |
| Opposite, `321230103012` | 2,240 | 28,376 |
| `112003330221` | 4,908 | 144,315 |
| All three available on the same row | **0** | **0** |

At depth eight every pair of these five tested columns occurs
together somewhere. Three is minimal **among the five tested**.
The eight-turn probe scan covered 226,631,865 normal middles in
11.63 seconds wall time on one low-priority Bespin CPU thread,
including setup. The full-table scan and this targeted scan answer
different questions. Only the former gives every free row's width.

## Counting the opposite-centre subset

The second target uses the unique nonidentity central element z of
the corner group. It exchanges six pairs of B sites. We test directly
that S V(z) is this row and that it remains normalized after any
choice of final frame. Free choices of edges, A centres and corners
give 84,978,715,852,800,000 such positions modulo frames.

At an edge with stabilizer size h there are 81² × 12 / h oriented
edge arrangements. At the representative, every hit on X permits
all 11,520 visible corners by variation of b at unrestricted cost.
Transporting to any other arrangement preserves the number of X
choices. A left A trit fixes the solved centre rows, and the right
trits and frames permute the possible X rows. Divide by 12 frames.

Weighting each hit by 81² × 11,520 / h gives **1,924,638,382,080**
possible positions through eight middle turns, about **0.002265%**
of this subset. The rest require a different route. The same calculation
holds for the exchanged checkerboards. This is evidence for a candidate
filter, not evidence of optimal distance.

## Reproduction

Run from `lower/h200` with Python 3 and a C++17 compiler.

```sh
python3 -B global_checker_same.py
python3 -B global_checker_same_test.py --full --direct
```

[Fixed points](results/global-checker-same.json) ·
[Full 7](results/global-checker-same7.txt) ·
[Full 8](results/global-checker-same8.txt) ·
[Probes 7](results/global-checker-same-probes7.txt) ·
[Probes 8](results/global-checker-same-probes8.txt)

In `lean`, build `Fto.Lower.GlobalCheckerSame` with Lake. The
[Lean development](../../lean/Fto/Lower/GlobalCheckerSame.lean)
checks the group identities, the conditional rejection and size
inequalities, and the arithmetic of the supplied masks. The concrete
enumeration and its completeness remain native obligations.
