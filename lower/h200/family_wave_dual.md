# Shortening a finish when centre colours agree

A table of **291 conditional shortcuts** repaired 13,393,491 gaps
in the [fixed-edge experiment](family_wave_slice.md). Choosing the
other alternating face class repaired 211,368. There were 1,874
positions in common, giving **13,602,985** distinct repairs and
**192** more complete slices on these inputs.

A slice here fixes the edge arrangement and the centre rows after
undoing the B corner action. It contains 11,520 positions, one per
corner action. Their displayed centre colours can differ. An ordinary
family fixes the displayed centre colours. For example the [slice
finished by switching classes · local file](../../docs/research/local-data.tsv#L66)
intersects 640 ordinary families. We have added no complete ordinary
families to the ledger.

## Compare both finishes on exactly the same positions

Use the two saved lists of scrambles of length at most 13. Append
native turn 0, then finish on B while leaving the edges unchanged.
That selects one of the 81 edge settings in each previous block.
Both lists have free, disjoint edge orbits. All numbers here are for
these selected positions alone.

The [two-class search](family_wave_dual.cpp) reconstructs both subgroup
tables. With the edges unchanged, the B distance is at most ten and only
97 of the 11,520 corner actions cost ten. Hence a prefix through 12,
followed by turn 0, suffices for its entire slice. For longer prefixes
take the intersection of the 97 misses after shifting them to common
corner indices.

The other option starts at the original endpoint **before** turn 0.
The required edge offset in A is then one turn of face 0. At that
offset the distance is at most ten for every corner action. Thus
each incoming endpoint supplies one *complete* A slice. Undoing the
visible A corner action gives its key. A gap from the B search is
repaired exactly when its corresponding key occurs in that A index.

Partition each centre row by its orbit under the opposite pure corner
actions. There are 66 orbits per row. Both keys for a target belong
to the same pair of orbits. Build an exact hash table per pair, keeping
full keys. To test completeness, stop at the first joint miss. To
measure partial gains, check them all. The two tests agree on every
newly complete slice key.

## Change the last eleven moves

For each of the 97 missed B actions x, the expensive continuation is
turn 0 followed by the ten turns for x. Look for an alternative through
ten turns with identical corner and edge permutations. Use a
[meet-in-the-middle search](family_wave_dual_probe.cpp) through five
turns on both sides. Every indexed candidate is compared on all 36
corner and edge sites. Of 9,846 matching pairs the retained table
has 291 distinct (target, difference) pairs after removing duplicates
and rejecting impossible centre cycles. A cycle longer than three
cannot be monochromatic. There are alternatives for 87 targets.
None preserves every centre label unconditionally.

For original continuation W and candidate Z, the colour test at
the end of the 13-turn prefix is

    apply Z and then undo W. Every centre site must retain its colour.

The [Lean proof](../../lean/Fto/Lower/FamilyWaveDual.lean) proves
this test necessary and sufficient once the corner and edge identities
hold. The driver checks those identities and lengths in the kernel for
[all 291 rules](results/family-wave/dual/run.rules).

The search stores rows after turn 0, so it conjugates the test by that
turn. For each of the 369,600 possible rows in each palette, record
which rules pass on that palette. There are only **537** different
answers on the first palette and **49** on the second. Intersect
each pair and merge rules for the same target into one 97-bit mask.
The resulting table has 26,313 entries. A second table translates
masks between entries with different corner actions in the same slice.
Count a target once, even when several shortcuts solve it.

## What changed

| Count | 248862 | 99549 | Total |
|---|---:|---:|---:|
| Slices tested | 12,345,151 | 16,608,494 | 28,953,645 |
| Complete from B alone | 958,637 | 1,412,867 | 2,371,504 |
| Initial gaps | 1,091,672,944 | 1,461,112,861 | 2,552,785,805 |
| Repaired by A | 83,271 | 128,097 | 211,368 |
| Repaired by shorter continuations | 5,516,476 | 7,877,015 | 13,393,491 |
| Repaired by both | 758 | 1,116 | 1,874 |
| Additional complete slices from shortcuts | 102 | 89 | 191 |
| Further complete slices from A | 1 | 0 | 1 |

Together these methods repair 0.533% of the initial gaps. The
[remaining 2,539,182,820](results/family-wave/dual/result.json) are
misses for these routes. No optimal distance follows. Most of the
work still needed for an exhaustive search lies outside these slices.

On the Mac, direct permutation tests and table lookups agreed
on all **34,658,938** eligible incoming scrambles before deduplication.
The [comparison](results/family-wave/dual/screen.txt) alternated the
order in chunks of 65,536. Summing time over two workers gives
35.93 seconds direct and 1.28 seconds indexed, about 28× for evaluating
the masks. The separate table and orbit preparation took about 0.40
seconds after rule discovery. This comparison excludes later grouping
and verification.

In wall time the shortcut run used 2.79 seconds for setup including
rule discovery and 8.06 seconds to replay, group and screen both lists.
Reconstructing and checking the 191 completed slices brought that total
to 14.18 seconds. These figures exclude the direct control, generating
the input lists, Lean and the [first](results/family-wave/dual/run248862)
and [second](results/family-wave/dual/run99549) all-gap A controls.
Those controls are needed for the exact A contribution. Neither the
timings nor the gain have been measured on a GPU.

For a compute allowance of six million GPU-seconds the
[census](BODY_CENSUS.md) would require averaging over 109 trillion new
position orbits per second for a direct cover. A single symbolic proof
could account for many orbits. The current experiment does not establish
a path to that rate.

## Verification

The native verifier uses the saved input scrambles for each new slice.
It reconstructs all 11,520 targets, tries the normal B finishes and
then replays alternatives directly without the colour table. All
2,200,320 positions in the 191 slices passed both 60-site and
72-sticker replay. Of these, 201 used replacements. Lean checked those
201 explicit solutions, all 11,520 solutions in the extra A slice and
their 11,520 inverse examples. The search totals, indexing and
completeness of the native lists remain external to Lean.

Run from `lower/h200` on a little-endian C++17 host with 128-bit
integers, Python 3.10+ and the repository Lean toolchain. Use a fresh
output directory for each native run. The last command also needs
the [free-palette factors](family_wave_free.md).

```sh
python3 -B family_wave_dual.py
python3 -B family_wave_dual.py --lean
python3 -B family_wave_dual.py --run ../../data/dual-audit
python3 -B family_wave_dual.py --run ../../data/dual-full --factors ../../data/free-rebuild
```

The default checks the summaries, rule permutations, edge orbits,
201 saved replacement solutions and the extra slice. The third command
also regenerates the rules and replays the 191 slices from compact
source lists. The last one repeats the full comparison and checks the
results against the saved evidence.
