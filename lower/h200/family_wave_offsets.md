# Testing two checkerboard entries across every centre colouring

In two [fixed-edge batches](family_wave_slice.md), **272 more blocks**
now have solutions through 23 for all 933,120 positions. This brings
the total to 321,577 of 28,953,645 touched blocks. These blocks cross
ordinary family boundaries. The ordinary family ledger and both bounds
are unchanged.

## What happens if we can supply two entries?

An entry here ends in native turn 0. The preceding scramble takes 12
or 13 turns. That leaves ten or nine turns on the four B faces. The
two entries have the same edges and belong to the same block. Fix
the first corner action. The second differs by one of 11,519 nonidentity
shifts. We tested each shift with all 369,600² balanced centre pairs.
These are conditional tests. Getting to the proposed entries within
budget is a separate problem.

| Turns left | Shifts complete with B alone | More shifts that can work for some colours | Shifts that never work with these rules | Fraction complete before → after |
|---|---:|---:|---:|---:|
| 9 and 9 | 660 | 1,395 | 9,464 | 5.7297% → 5.7797% |
| 9 and 10 | 10,864 | 590 | 65 | 94.3137% → 94.5643% |
| 10 and 10 | 11,519 | 0 | 0 | 100% → 100% |

The fractions weight each shift and each balanced colouring equally.
Each row represents 1,573,543,319,040,000 combinations. The rules
add 787,307,510,016 in the first row and 3,942,195,698,880 in the
second. **Finding one shorter entry has far more leverage** in this
model than extending the list of conditional finishes. Actual entries
can be distributed very differently. No frequency here estimates how
often we find such a pair.

### Counting without expanding the product

Let d map the first entry's remaining corner action x to the second
entry's required action dx. The edge offset t stays the same. Compute
the [common misses](family_wave_slice.md) for this shift and these
two budgets. In the first entry's coordinates the A centre row of the
second entry is the first row acted on by the pure corner action for
d⁻¹. The B centre row stays fixed.

A shortcut tests whether certain sites have equal colours. For each
side, renaming four colours leaves 15,400 possible partitions. Store
the partitions satisfying each site equality as a bit set. Intersect
the required equalities of one shortcut on each side. This gives a
rectangle of acceptable pairs. Transfer the second entry's site tests
back to the first coordinates before combining them.

For a given miss we need the union of these rectangles from both
entries. To fix every miss we need the intersection of those unions.
The [counter](family_wave_offsets_pairs.cpp) starts with both full sets.
It splits the first set by the next shortcut test. On the passing
branch it adds the allowed second rows to a running union, restricted
to those still possible. Once the union covers the remaining second
rows, advance to the next miss. The branches are disjoint. Multiply
the sizes of the surviving sets at each leaf and sum. Multiply by
24² to restore names.

Swapping the two axes of the rectangle calculation reproduced the
same [per-shift counts](results/family-wave/offsets/pairs) byte for byte.
The file lists only shifts with positive extra coverage. Each row gives
the two budgets minus nine, d and the count before restoring names.
Six [direct controls](results/family-wave/offsets/pairs2.txt) tested all
237,160,000 partition pairs each using the separate mask lookup and
direct corner composition. These include a five-miss shift for which
only 100 pairs work and a one-miss shift with no qualifying pair.

## Where the rules come from

Write W for turn 0 followed by a shortest B finish outside the
remaining budget. Look for Z on any faces, through ten or eleven
turns respectively, with the same corner and edge action as W.
We can replace W if applying Z and then undoing W fixes the colours
at the preceding endpoint. Every cycle on the centres must be
monochromatic. No rule here works unconditionally.

The [generator](family_wave_offsets.cpp) joins halves through 5+5
turns and uses 6+5 for the extra turn. Group the edges by the four
triples of the B faces. Subtract the cyclic phase of the first label
observed in each triple. Matching these normalized keys between the
first half after undoing turn 0 and the inverse second half handles
all 81 relative edge settings at once. Subtract the phases to recover
the offset and check the actual permutations. For the 32 actions
at distance eleven there are just two corner actions. Indexing the
second half by its required corner action as well reduces the longer
join from 618,158,703 visits to 554,241. Both generators emitted the
same [8,052 rules](results/family-wave/offsets/rules). Each row records
the budget minus nine, the action index, W and Z in native hexadecimal.

| B budget | Gaps before | Rules | Gaps with some rule | Mean repaired | Best repaired |
|---|---:|---:|---:|---:|---:|
| 9 | 2,489 | 7,419 | 2,019 | 17.0534 | 431 |
| 10 | 32 | 633 | 32 | 0.4767 | 16 |

Even when each gap has some rule, no single colouring can repair all
32. These maxima let us skip all single entries at these budgets when
we only want complete blocks.

The [lookup](family_wave_palette81.cpp) groups centre rows by which
tests pass. There are 4,003 and 4,793 signatures and just 10,727
different masks of repaired actions across all 19,186,379 signature
pairs. A [second implementation](family_wave_palette81_check.cpp)
compares both paths directly on each side and recomputes every mask.
The means above are weighted by the number of named colourings.

## Test on supplied scrambles

Of 65,551,745,437 previous gaps in the two batches, the rules repaired
460,470,914 (0.7025%). This includes all 13,393,491 repairs at the
[unchanged edge setting](family_wave_dual.md). We excluded the
separate A finish from this comparison. The remaining 65,091,274,523
gaps are unresolved by this test alone.

The [audit](family_wave_offsets_audit.cpp) checks all 933,120 shared
suffixes, then reconstructs the 272 new blocks from 841 entries.
Outside each block's best entry it checks 342,856 positions. Other
ordinary B finishes handle all but 283. For these it tries the
alternatives directly. The entries and exception solutions replay in
the 60-site and 72-sticker models. The [Lean theorem](../../lean/Fto/Lower/FamilyWaveOffsets.lean)
and generated kernel checks verify the conditional shortcuts and
all 283 individual solutions. Block enumeration, colour counting
and coverage of the other positions remain native checks.

## Which parts save time?

The [first comparison](results/family-wave/offsets/timing.json) ran
the full repair count, two scans for complete blocks only, then the
full count again. The scans read both existing factor lists, rechecked
both puzzle models, built their colour tables, and emitted the identical
entry lists for all new completions. The full count averaged 9.13 s.
The filtered scan averaged 8.75 s. They answer different questions.

The [second comparison](results/family-wave/offsets/comparison.json)
used the same order with two ways to find complete blocks. Both stop
at the first unresolved gap, skip single entries and accept pairs
whose B finishes alone suffice. The extra shift test applies only to
blocks with exactly two distinct entries. A third could resolve a gap
left by the pair.

| Scan on both input lists | Colour lookups | Trial 1, seconds | Trial 2, seconds |
|---|---:|---:|---:|
| Full repair counts | 29,748,903 | 9.48 | 8.78 |
| Skip single entries and stop early | 1,285,478 | 7.59 | 8.28 |
| Also exclude impossible pairs, same comparison | 371,604 | 7.39 | 7.70 |

Skipping 456,937 two-entry blocks saves 71.1% of the remaining lookups.
Most time goes to replay. The roughly 5% difference between the last
two rows is small relative to run variation on this shared CPU.
Generating the reusable pair table cost 1.13 s. With that cost charged
to one batch, the extra filter lost time. Use the saved table for
repeated batches.

Other one-time native costs in the same run were 2.79 s to generate
the rules (14.63 s for the control), 2.87 s for the colour cross-check
and 0.84 s to audit the new blocks. Starting with factor files and
charging these costs plus the pair table and the first comparison's
filtered mean gives about 16.38 s. This excludes the original factor
search, compilation, Python checks, alternate controls and Lean.
No GPU measurement or full-search time follows from these CPU trials.

## Reproduce

Use a little-endian C++17 host, Python 3.10 or later, and the project's
Lean toolchain. From `lower/h200` use new output directories. The first
command checks the saved counts and solutions, then verifies the Lean
source digest. The second rebuilds the pair census and audits the
completed blocks and masks without either large input list. The third
also regenerates both rule tables and runs both comparisons using the
files from [the free palette search](family_wave_free.md).

```sh
python3 -B family_wave_offsets.py --lean
python3 -B family_wave_offsets.py --run ../../data/offset-audit
python3 -B family_wave_offsets.py --run ../../data/offset-full --factors ../../data/free-rebuild --compare
```
