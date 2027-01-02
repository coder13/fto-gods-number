# A complete-block baseline on every B edge stripe

Use the directed triangle invariant of DirectedStripe. Start with all
81 A trit actions, then prepend single moves. A prefix acting on the
left conjugates the directed label permutation. Quotient each BFS layer
by the 24 side-preserving transformations. This samples neither the
edges nor the starting colourings. All 246400 signatures are represented
in 10568 orbits. Replay each chosen opening and use one transporter per
signature, the first in global_checker_fresh_stripes.reps order. Each
signature identifies exactly one edge stripe because it is invariant
and the total number of stripes equals the number of attained signatures.

| Opening | Orbits | Stripes | Complete blocks |
|---:|---:|---:|---:|
|0|9|81|933120|
|1|30|624|7188480|
|2|232|5418|62392350|
|3|1588|37566|431277506|
|4|5749|135761|1283759029|
|5|2932|66752|231027691|
|6|28|198|148343|

For prefix length d, keep each A action of cost at most min(11,12-d)
at the prescribed trit offset using ShellData. The final B block has
diameter at most 11. Equal B blocks at equal edges are exactly the
ones with equal visible states after restoring corners by zero-edge
B action. For acceleration, if two distinct A actions g and f could
coincide then f g⁻¹ and g⁻¹ f must belong to the two respective
palette stabilizers and be conjugate. Compute stabilizers after the
fixed A trits, and expand all eligible actions for exact site comparison
when the nonidentity conjugacy classes intersect. The other rows are
injective. See global-checker-rectangle.md for the stabilizer criterion.

Native total 2,016,726,519 disjoint complete B blocks, from 2,021,124,494
offers. Each has 933,120 rotation classes. At least 712 blocks per
stripe. The exact complement of this schedule is 33,659,263,007,273,481
blocks, or 31,408,131,497,347,030,590,720 rotation classes. A legal
state is outside iff its aligned corner-normalized key is missing from
its owner's eligible bank. No comparison with historical coverage is
assumed. The count is in rotation units. Further symmetry was used to
transport the construction, not to divide the mass again.

Run global_checker_all_stripes.py with a fresh output path and compare
to results/global-all-stripes.tsv. Fields are directed successor bytes,
opening (- for empty), A trit, orbit size, eligible actions and distinct
blocks per stripe. Local setup 1.76 s and count 5.22 s. Run
global_checker_all_membership.py to validate all owners, 168 hits and
168 misses. AllStripes.disjointUnion kernel-checks soundness and mass
given shell bits, correct action coordinates and pairwise separation.
The concrete schedule, transports, stabilizer checks and numerical sum
remain native. The separate global_checker_two_run_cover.cpp uses the
jan1-cover input2.txt and capacity.cpp interface to count inverse edge
distances when both orders are permitted. Its classes are different.

A single prefix buying the whole 11-turn B finish cannot cover globally.
Even granting all 29,393,241,312,033 trace-normal prefixes through 12
distinct blocks covers under 0.088% of 33,659,265,024,000,000 blocks.
The fixed-side baseline is a control for multiple partial entries.

## Tied arrivals and the fixed-offset obstruction

Run global_checker_tied_masks.py 12 and global_checker_tied_masks.py 64
ordinary. The first takes the lowest retained fractions in the baseline,
the second samples size-24 orbits with fixed seed 1141692. Each
representative has 136604160000 possible B blocks. Keep the earlier
complete blocks, then examine blocks whose cheapest chosen arrival costs
13. Transport the 32 missing actions to each other arrival costing at
most 16 by multiplying on the left by its inverse corner action times
the first corner action. Cache by this relative action and helper cost.
The physical check reconstructs each missing action at its actual trit
by cancelling the trit representative's corner action before appending
that representative.

| Sample | Prior | Cost-13 anchors | Completions | Remaining anchor holes | Comparisons | Patterns |
|---|---:|---:|---:|---:|---:|---:|
| Selected 12 |71964|9656|2469|227436|2563|32|
| Ordinary 64 |512089|183387|611|5846498|695|27|

The ordinary test thus completes 512700 of 8742666240000 blocks including
the baseline, before symmetry expansion. Others have no full certificate
here. Holes count only anchor residuals. Selection, shell and relative
transport checks are native. The controls took about 0.62 and 2.6 s.

For one fixed opening and A trit, all A variants share the same colours
on A-face centres S, since the varying zero-edge A action fixes S. In a
single B block these arrivals have identical edges. Their relative B
actions have zero trits, preserve S colours and belong to the stabilizer
K of this oriented palette. Therefore granting all K arrivals at the
cheapest price is optimistic. For suffix budget d, corner c and final
trit i, the test is whether some h in K has distance(h c,i) at most d.
It suffices to use h instead of its inverse because K is a group. No
individual target block is needed for the test.

Run global_checker_stabilizer_mask.py. It checks all 933120 action
distances against independent native BFS, classifies the 369600 balanced
palettes into 631 stabilizers, groups them under physical conjugation
into 44 types, and rechecks completion independently on all 631.
Local time 7.28 seconds. With seven turns left every type misses at
least 7722 positions. With eight turns left only 3696 oriented palettes
pass, all of order 18. With nine turns left 42432 pass. The palette at
a normalized key can have a different conjugate stabilizer from the
arrival. Order is unchanged, so at eight turns at most 3840 normalized
active colours per inactive coordinate need examination even with all
helpers granted. This applies to a single fixed offset and opening
with all arrivals costing at least 15. It does not prohibit pooling
different openings, different offsets, other edge alignments or exits.
