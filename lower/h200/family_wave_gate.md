# Can a set of routes finish a family?

A family fixes the edges and both sets of centres. To finish it we need a
solution of at most 23 turns for every one of the 11,520 legal corner
arrangements. We can often tell very quickly when the routes we have
chosen cannot supply all those solutions. The family remains open for
other routes.

We tested the two [10+13 meeting groups](family_wave_free.md) 248862
and 99549 together. **Five corner checks sufficed to rule out complete
coverage by this pair across 1,135,411,200 families.** No family was
solved by the test. No scramble was proved to need 24 turns.

## What the screen found

Fix the edge permutation used in the earlier benchmark. Its stabilizer
among the 576 actions is trivial. Choose 128 different partitions of the
first centre class A, starting with the earlier partition and shuffling
its labels with seed 61231 for the rest. For each partition allow all 24
namings of A and all 369,600 arrangements of the second class B. These
panels are disjoint, even modulo the 576 actions.

Each row below tests a different corner arrangement taken from a solved
frame. The third column counts each family once for that row, including
hits from either meeting group. The last column requires success on
every row through the current one.

| Corner ID | Matching pairs | Distinct families hit | Passed so far |
|---:|---:|---:|---:|
| 1189 | 12,167,608 | 9,500,852 | 9,500,852 |
| 11216 | 12,147,675 | 9,485,125 | 82,890 |
| 7653 | 12,016,963 | 9,391,213 | 727 |
| 2980 | 11,935,556 | 9,336,210 | 11 |
| 5556 | 11,978,987 | 9,370,993 | 0 |
| 2464 | 11,988,173 | 9,370,016 | 0 |

Across six rows, 72,234,962 matching pairs produced 56,454,409 distinct
starting positions. Some were already in the earlier benchmark. The
sixth row is a control. On the first panel alone we also compared all 12
frame-aligned corners with 52 other corners sampled without replacement
(seed 51123). Mean families hit per row were 73,122 and 73,060 respectively.
This one edge and two groups give little reason to treat aligned corners
as a reliable hardness signal.

## Checking one corner directly

The [full scan](family_wave_free.cpp) generates all compatible starts
and groups them by family. The [corner lookup](family_wave_gate.cpp)
instead fixes the requested starting corners first. For each setup,
apply its turns to those corners and undo its meeting symmetry.
This gives exactly one required corner arrangement on the solved side.
Index solved-side endpoints by the partition of the matching palette
and by blocks of 64 corner IDs. Within a block check the exact ID.
The two palettes may swap, so both index directions are available.

One match determines the four colour names on A and the entire B row
by undoing the site and colour permutations. Set a bit at
`369600 * A_name + B_rank`. Union the bits from both groups for a single
corner **before** intersecting across corners. Different groups may
supply different solutions. The [wide scan](family_wave_gate_wide.cpp)
reuses the required corner IDs and endpoint tables across partitions
and translates the names back to each input's original labels.

## A ceiling for all centre assignments

For the fixed edge there are 369,600² = 136,604,160,000 families. With
both palettes free, every pair of a setup and a distinct solved-side
endpoint in the same group supplies exactly one starting position.
Several pairs may supply the same position. Let L(g,w) count setups
with symmetry g and corner action w, and R(y) count distinct endpoints
with corner arrangement y. For each starting corner k, sum

```
L(g,w) × R(inverseSymmetry(g, applySetup(w,k)))
```

over g and w within each group, then add the two groups. This counts
16,694,550,232,176 pairs over all k, with multiplicity. The smallest
row was 1,425,752,267 at corner 9178. Each complete family needs at
least one hit there. Thus **at most 1.044%** of these families could
be complete via this collection, before accounting for any overlap.
The [forward control](family_wave_gate_volume.cpp) checked all
132,710,400 corner table entries by composition on 24 sites, then
summed each setup's forward contributions separately. All 11,520
totals matched. The two calculations share the factor replay code.

This also gives a budget for extending the search. With both centre
classes free there are 1,573,679,923,200,000 starting positions on this
edge. The total count alone falls short by a factor of 94.26. At corner
9178, additional routes must supply at least 135,178,407,733 more hits,
even if all existing pairs for that corner hit different families.
On the 128 measured panels, the exact shortfall at corner 2980 is
1,135,411,200 − 9,336,210 = 1,126,074,990. These requirements are
specific to covering this entire edge by supplying individual matches.
They do not apply to a proof that covers a set of starts symbolically.

[Lean](../../lean/Fto/Lower/FamilyWaveFree.lean) proves membership
equivalence (`probe_iff`), soundness of hits (`hit`), the necessary
condition for completion (`necessary`) and the list length bound
(`probe_ceiling`). The theorem `supplement` bounds the number of
additional matches needed from new groups using either old pair counts
or a list of distinct old hits. Use one representative path per distinct right
endpoint as justified by `compress`. This deduplication concerns
forward starts only. The numerical census, generation of inputs and
implementation of the index remain native checks.

## Timing and cross-checks

Three local CPU workers, using previously generated path lists.
[Times](results/family-wave/gate/timing.json) include replay and
index construction, excluding compilation, path generation and the
separate validation jobs. The earlier [factor run](results/family-wave/free/timing.json)
took about 37 seconds to prepare both lists.

| Work | Wall seconds |
|---|---:|
| Full scan instrumented to extract 64 masks, original panel | 32.10 |
| Direct lookup of the same 64 masks | 15.88 |
| Six masks per panel across all 128 panels | 37.03 |
| Additional count for all 11,520 corners, multiplicities only | 3.30 |

The wide run spent 23.17 seconds filtering after preparation. The
full scan also produced counts for all corners, so the observed
2.02× ratio applies to obtaining those 64 masks with these programs.
It does not measure a speedup for completing a family. Times vary with
machine load. A [fresh build](results/family-wave/gate/rebuild.json)
using the same path lists reproduced the tables and control hashes.
The 64-mask comparison took 30.32 versus 14.01 seconds and the wide
screen took 26.81 seconds. Under heavier load even the single-panel
six-mask repeat took 77.87 seconds. There is no GPU projection here.

We compared all bits on the original panel and the seventh panel, chosen
after seeing it had one survivor after four checks. The [control](family_wave_gate_control.cpp)
uses the earlier full enumeration. The survivor at index 7,944,857
had only 49 + 73 = 122 distinct covered corners. The fifth check
correctly discarded it. The original full counts also matched the
previously saved digest. The other 126 panels have no full-scan control.

## Reproduction

From `lower/h200`, the first command checks the saved tables, seeds and
arithmetic. The second builds the native tools in a new directory,
generates factors, repeats the searches and validates both controls.
Use Python 3.10+ and a little-endian C++17 host.

```sh
python3 -B family_wave_gate.py
python3 -B family_wave_gate.py --run ../../data/family-wave/gate-new
```

Append `--screen-only` to regenerate and check just the 128-panel
table and corner totals, skipping both full scans and other controls.
Optionally append `--factors PATH` pointing to a previous
`family_wave_free.py --run` directory. The driver checks all four factor
digests. The [saved results](results/family-wave/gate/result.json) give
the input and control hashes. In the same directory, `test.tsv` stores
corner ID, total pair count across the fixed edge, per-group matching
pair counts on the original panel, distinct hits and cumulative survivors.
`wide1.panels` stores A rank followed by six triples in table order.
`wide1.volume` lists pair counts by zero-based corner ID.
