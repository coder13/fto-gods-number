# One ending table for eight continuations

On the two [existing lists](family_wave_fold.md), we found solutions
through 23 for **76,633 further checkerboard blocks**. The combined
total is 21,009,664 of the 230,034,313 blocks touched. Each block
contains 933,120 positions obtained by turning the four B faces. It cuts
across ordinary families. These are selected inputs and overlapping
experiments. This result changes neither bound.

## Six-turn endings

Take an eight-turn start followed by a six-turn ending P. Replace P
by Q followed by a B action h. Check that both paths reach the same
position. If the original entry needs B action x, the alternative needs
hx. The length of the shortest B realization of hx is what counts.
Charging the lengths of h and x separately could miss solutions.

A 14-turn entry leaves only nine moves for B, missing 2,489 of the
933,120 actions. An alternative entry through 12 always suffices. One
at 13 misses 32 actions. Translate its misses back by the inverse of h,
then intersect with the original misses. Two replacements can cover
each other's remaining exceptions. For example, in the native hexadecimal
notation, `346cb0` has the same action as either `fc640 7` or
`b6730 be46bcfb`. The part after the space is h. Both alternatives
together with the original suffice for every centre colouring.

The [generator](family_wave_fold_probe.cpp) uses normal sequences with
a final A turn, no preceding opposite turn and no repeated face. It
orders neighbouring opposite faces. We fix the last turn to 0 using a
puzzle symmetry and take all 336,960 normalized six-turn endings. The
candidate list gives shorter Q with compatible corner and edge effects.
Centre colours must agree along cycles of the remaining permutation.

For each palette there are 15,400 partitions into four unnamed triples.
Each equality selects a bit set of partitions. A rule is the product
of one set for each palette. To combine rules, intersect both sets
and intersect the missing B actions. Stop if a palette set becomes
empty, the misses cannot shrink, or a known sufficient rectangle already
contains this one. Keep only maximal sufficient rectangles. For each
ending the [builder](family_wave_strip.cpp) measures the union by
splitting the first set into disjoint pieces, accumulating the second
set on each piece. Repeating with palettes exchanged gives identical
counts. The single-rule union is measured before joint rules can
displace single rules.

| Census over these candidates | Count |
|---|---:|
| Endings with a candidate | 141,879 |
| Endings succeeding for some colour pair | 136,878 |
| Endings working universally with a single alternative | 1,575 |
| Additional universal endings using two alternatives | 60 |
| Sufficient rectangles retained | 651,237 |
| Of these, using two alternatives | 4,536 |

Restoring 24 names on each side gives 584,319,513,918,528 sufficient
ending and colour combinations from single alternatives and
592,223,213,009,664 with joint alternatives. That is **1.2866%** of
46,030,137,753,600,000 uniformly weighted combinations. Real positions
remaining after prior tests have a different distribution.

## What worked on actual scrambles

The [batch scan](family_wave_strip_scan.cpp) checks 2,695,680 mappings
back to the normalized last turn. It tries only normal 14-turn
scrambles whose last pair cannot be shortened or moved into B. The
baseline still uses every input. Search stops at the first successful
scramble for each unresolved block.

| Input edge ID | 248862 | 99549 |
|---|---:|---:|
| Input scrambles | 15,433,778 | 21,878,151 |
| Additional complete blocks after simplifying the join | 39,665 | 45,889 |
| Already counted in the previous single-turn test | 4,152 | 4,769 |
| **Net additions** | **35,513** | **41,120** |

The overlap test compares block keys, so different scrambles reaching
the same block count once. The 85,554 successes in 111,510,134 trials
repair 186,236,253 gaps relative to join simplification alone. Of the
successes, 147 use a pair of alternatives. The [summary](results/family-wave/strip/result.json)
uses the previous edge stabilizer check and allows for all possible
overlap on the exceptional edge. At least 19,595,231,688,960 position
orbits occur in the combined complete blocks. This figure includes
previous work.

The [recorded CPU scan](results/family-wave/strip/scan.txt) took
4.17 and 5.55 seconds using the table, versus 5.87 and 5.58 seconds
checking the raw choices directly. Both used the same two-thread groups
and normalization. Preprocessing and grouping the inputs took another
7.73 seconds total. Emitting witnesses took 0.18 seconds. A repeat
under different load took 10.41 and 15.30 seconds for the table versus
9.81 and 16.77 seconds directly. The table's construction alone took
12.12 seconds in the [saved census](results/family-wave/strip/census.txt).
Reuse is essential. Neither timing includes factor generation or Lean.
The direct scan only measures whether coverage succeeds. Its choices
can differ from those in the retained certificates.

## Checks and reproduction

The [native audit](family_wave_strip_audit.cpp) replays the saved
scrambles on 60 sites and 72 stickers. It checks all 7,464,960 B
transitions. Sorting the alternative lengths and shifts gives 10,720
distinct plans across the examples and universal rules. Checking each
plan once from the original entry needs 26,682,080 exception tests.
Starting from the shortest entry instead needs 300,768, with 1,016
requiring another alternative. Both checks passed.

[Lean](../../lean/Fto/Lower/FamilyWaveStrip.lean) shares the first
eight turns in the two replays. Kernel checks certify 85,701 entry
pairs and 1,695 identities for the 1,635 universal endings. Subgroup
coverage, grouping, counting and symmetry accounting remain native.

Run in `lower/h200` with a C++17 compiler, Python 3.10+ and the project
Lean toolchain. Use fresh output directories. The full run uses the
[free palette factors](family_wave_free.md) and compares all saved
certificates byte for byte.

```sh
python3 -B family_wave_strip.py
python3 -B family_wave_strip.py --run ../../data/strip-audit --lean
python3 -B family_wave_strip.py --run ../../data/strip-full --factors ../../data/free-rebuild
```
