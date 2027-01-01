# Full FTO God's-Number Foundation Spec

Last updated 2027-01-01.

This repository is a native C++17/CUDA research workbench for regular
Face-Turning Octahedron (FTO) God's-number work. The computer-assisted upper bound is 32.
The exact value remains open.

The current purpose is to build trustworthy machinery:

```text
coordinate engine
move tables
rank/unrank functions
projection pattern databases
optimal verifier
candidate search
portable proof and handoff artifacts
```

## Progress ledger for the 23-turn research history

**Completed.** [The road to 23](docs/road-to-23/) connects the earlier
solver and proof of 32 to the December distance-23 verification, shared
searches, checkerboard certificates and the A40 measurements. The
research snapshot includes results from separate worker archives. The
older entries below describe the work at their respective milestones.

**Acceptance checks.** The [replay guide](docs/road-to-23/evidence.md)
provides two Python checks. The 12,514 CPU paths cover 11,516 corners
with symmetry. The other four have 23-turn witnesses. The two-entry
example covers all 933,120 members of one block. The timing audit
rebuilds 9,072 edge assignments and reproduces 127.51 equivalent
A40-days from 21.6771342 measured warm seconds.

**In progress.** The exhaustive lower-bound search depends on the
external computation. Global scheduling, deduplication across runs and
completion of every residual case remain open for the upper bound.

**Next.** Measure additional distinct solutions against a fixed starting
inventory and charge for the unresolved cases. The panel extrapolation
alone supplies no completion date or new upper bound.

## Lower-bound progress

**Completed.** The [CPU tools](lower/README.md) handle solution depth,
case extraction, resume checks and all twelve solved frames. The
[GPU worker](lower/h200/README.md) searches corner families in a common
body. Lean checks [two conditional reductions](lower/LEAN.md) to a
depth-23 exclusion, with and without the stabilizer.

**Acceptance checks.** Six CPU regressions passed. H200 comparisons with
unrestricted sticker search passed through depth four, including a
production edge-index smoke test. Lean checked the reductions and
small examples on both architectures. No new lower bound follows yet.

**In progress.** A depth-23 search needs complete coverage of every
required shard. **Next.** Measure a small set of deeper shards against
unrestricted search before committing to a full run.

## Progress ledger for the upper bound

**Completed.** Separated the five lower-bound command sources from the upper
search. Shared engine and executable names are unchanged. Reproduced the Chen
depth distribution and computed shortest-route terminal sets on an RTX 3050.
The joint filter reduces the sufficient finish set to weight 2,448 of 5,520,
plus 138,240 cases solved directly in at most 26 moves. The [upper-bound
report](upper/README.md) records the interpretation and limitations.

The [route count](upper/results/routes.log) isolates 2,833,920 cases with
at most twelve certified side-tagged outcomes. Their union with the
weight-1,788 filter exceptions has 7,476,480 positions in 157,254 orbits.
The native orbit check passed. Lean checks packed replay soundness and a
[fractional counting bound](upper/MASS.md). The depth-16 GPU pass leaves
7,981,643,887,461 positions unchecked on ten labels.

Lean checked 157,254 explicit solutions in 39 packed batches and their
symmetry images. [The independent check](upper/results/words.log) recovered
the 7,476,480 fixed-corner positions from the committed proof inputs.

[Fibre.allCorners](lean/Fto/BaseCover.lean) checks the complete orbit of
each of 38 edge and centre bases for arbitrary legal corners. A full Lean
build passed 251 jobs. At prefix depth 15, one excursion of up to five turns
leaves 7,326,542,374,031 targets unchecked on the selected ten labels.

[Join.reduce32](lean/Fto/Joined.lean) discharges the two-sided compatibility
test in Lean using 54 representatives and 81 edge arrangements. The full
build passed 263 jobs. The [post-exception optimization](lean/Fto/Residual.lean)
proves both minima for its 55 necessary constraints under the census inputs.

[Physical.key32](lean/Fto/ColourKeys.lean) reduces the two physical
hypotheses to single-side entrance comparisons and balanced B-colour
keys over 27 ring types. The kernel checks 531 short offsets and the
symmetry and corner maps. The complete build passed 283 jobs.

The expanded [route census](upper/results/routes32.log) visits 25,085,166
slots and 1,306,339,487 shortest words. Up to 32 side-tagged signatures
there are 159,805,440 starts. The depth-16 one-excursion traversal and the
prior (11,11) proof leave 13,410 of them. Lean checks all 353 survivor
representatives. The build passed 289 jobs. Census and transfer remain
external inputs. The ten-label finish still has 4,006,948,627,063
unchecked positions in this GPU search.

[Fibre.directTwenty](lean/Fto/Twenty.lean) adds twelve classes, giving
50 complete corner tables and an external count of 9,826,560 fixed-corner
positions. [DeepOptimal](lean/Fto/DeepOptimal.lean) verifies minima for
62 constraints after granting the transfer through 32 signatures. A full
Lean build passed 319 jobs.

[Repeated first returns](upper/results/repeat-15.log) reduce the number
of unchecked finishes on the extended ten labels at prefix depth 15 to
6,442,135,778,765. CPU and GPU shortest-key counts agree through depth 13.

[Family.joined32](lean/Fto/FamilyJoined.lean) verifies both finite
compatibility checks. Lean checked 157 complete corner tables, including
107 new ones. The [external orbit audit](upper/results/family-bases.log)
finds 36,529,920 distinct starts. The full build passed 551 jobs.

The [depth-16 repeat search](upper/results/repeat-16.log) leaves
2,109,854,967,472 positions on the 11 labels and 3,252,035,166,002 on
the ten. Combining both traversal results through 32 signatures leaves
11,070 known direct cases. The longer jump exporter checks all 160,832,952
lifts through lengths six and seven.

[NativeFinishes](lean/Fto/NativeFinishes.lean) verifies complete 22-turn
solutions for all A shifts of 607,578 distinct balanced keys in the 11-label
family. [SparseFinishes](lean/Fto/SparseFinishes.lean) verifies 576,206
distinct keys with up to 32 exceptional shifts each. The full build passed
795 jobs. The disjointness between the two lists is checked externally.
[Independent replay](upper/results/audit13.log) of alternate witnesses
through length 13 leaves 694,131 of 18,438,592 exceptions in the second
list. This improvement remains outside the Lean kernel.

[Relative13](lean/Fto/Relative13.lean) proves that a compatible pair of
solutions of lengths 12 and 13 settles the whole shift orbit. Lean checks
9,582 passing relative corner indices among 11,520. The build passed 803
jobs. Applying the test to specific alternate words is separate work.

[TwinFinishes](lean/Fto/TwinFinishes.lean) discharges every shift on
346,389 of the 576,206 sparse keys. The kernel verifies the flagged count
and the resulting upper limit of 7,354,144 unmarked tests. The full build
passed 927 jobs. [External replay](upper/results/audit14.log) at length
14 checks 1,493,906 additional witnesses and leaves 40,479 shifts over
3,501 keys before any individual recovery.

[TripleFinishes](lean/Fto/TripleFinishes.lean) applies the 13-turn
relative check through a table of 128 representatives with 12,288
individually verified variants. Lean proves all shifts on 509,821
of 576,206 keys, leaving at most 2,124,320 shift tests for that list.
The full build passed 1,089 jobs.

The [bounded breadth run](upper/results/beam147-families.log) found
fewer complete keys overall. Combining its witnesses with earlier sets
reduced the [external transfer remainder](upper/results/merged-transfer.log)
from 11,070 to 10,998 starts, all in the known direct set. Census checks
and strict inclusion of the two residual lists passed.

[Direct word recovery](upper/results/archive.log) solved all 40,479
remaining length-14 tail targets in at most 22 turns, with unrestricted
CPU solutions for the last three. The [word archive](upper/results/tail-words.tsv)
passed native replay. The six CUDA search configurations compiled, and
the Rust prefix-code test passed. The complete kernel replay is recorded below.

[Thin9](lean/Fto/Thin9.lean) proves the 2,489-shift residual for one
length-13 anchor. The build passed 1,111 jobs. The [independent audit](upper/results/audit-new13.log)
replayed 1,543,006 words on 800,707 keys outside the first two lists.
Of those, 296,475 have complete coverage in the external intersection
test, with 885,757,370 shifts unchecked on the remaining keys.

[Union.census](lean/Fto/CompletedKeys.lean) proves all A shifts for
1,183,784 distinct balanced short keys. The [212 replay groups](upper/results/final-groups.log)
check all 2,124,320 outstanding shifts. The archive and original recovery
directories generated identical group counts, and all 110 merge pages
passed. The full build passed 2,009 jobs. The census and reduction use
only propext, Classical.choice and Quot.sound.

[First returns](upper/results/return-keys.log) through seven moves give
533,014 keys outside the two original lists. [ReturnShort](lean/Fto/ReturnShort.lean)
checks every shift for 79,725 internally distinct keys. The twelve-turn
[external replay](upper/results/ret7-audit12.log) settles another 144,351.
[PairNine](lean/Fto/PairNine.lean) proves a triple criterion conditional
on a complete difference table. The full Lean build passed 2,039 jobs.

[ReturnBase](lean/Fto/ReturnBase.lean) checks 1,716,798 distinct keys
in a four-way merge. All shifts solve on 1,263,509 keys. The other
453,289 keys have at most 32 exceptional shifts each. [KeyBound](lean/Fto/KeyBound.lean)
bounds the full short family by 4,065,600 and the possible exceptions
by 2,802,091 after subtracting the census. The full build passed 2,461
jobs. [External replay](upper/results/ret7-audit13.log) through 13 turns
leaves 928,292 shifts on the fourth list.

[Repeated returns through seven turns](upper/results/seven-15-families.log)
leave 1,945,298,499,144 of 74,494,328,832,000 short positions unresolved
at prefix depth 15. All four GPU logs pass the census checks. Native
and GPU key totals agree by depth through 12. The [mask transport
test](upper/results/projection-test.log) verifies all 66 colour orbits
and 311,040 sampled corner lookups.

[ReturnCensus](lean/Fto/ReturnCensus.lean) verifies all shifts for
1,640,483 distinct balanced short keys. The [pair search](upper/results/return-pairs.log)
includes 7,438 successful one-turn setup adjustments. The kernel
checks the 2,425,117 upper limit on exceptional keys and 2,442,080
remaining shift tests in the fourth list. The full build passed 2,557 jobs.

The [reverse search](upper/reverse.cpp) reproduces all 40,479 original
tail solutions with a 22-turn limit. The two passes solve 40,462 and
17 requests respectively. Independent replay and a second deterministic
run agree. These keys were already counted in the Lean census.

[Exact corner transport](upper/results/seven15-check.log) agrees
byte for byte with direct evaluation on the 166,464 deep32 bases.
The intersection with earlier searches leaves 7,206 positions, all
among the directly certified 13,410. This is an external comparison.

[Native depth thirteen](upper/results/seven-audit-new13.log) adds
1,176,863 keys and completes 554,287 in external replay. The
[smaller pair table](upper/results/small-nine.log) independently
reproduces every intersection size. Lean proves the generic
[transport and edge lookup](lean/Fto/SmallNine.lean). The GPU runs
through twelve agree key by key. At thirteen the original jump pruning
omits 32 native keys, all explained by the permutation test.

[The nine-turn index](lean/Fto/NineIndex.lean) covers the 2,489 tails.
Lean checked a left inverse on all 11,520 corner permutations, two
actions on the tail indices and the composition rule for all 24
symmetries. [NineTest](lean/Fto/NineTest.lean) allows a different
extra anchor for each residual shift. Its table premise remains explicit.

[Eight-turn returns](upper/results/eight-jumps.log) give 11,963,784
excursions of length eight. The two implementations agree. Native
[replay and overlap checks](upper/results/eight-keys.log) add 113,165
keys through twelve, including 18,599 outside the prior thirteen-turn
list. The full external primary count is now 1,829,963.

The [seven-turn depth-16 search](upper/results/seven-16-families.log)
leaves 624,947,887,208 positions unchecked on the eleven labels. The
[eight-turn comparison](upper/results/eight-open-translate.log) agrees
on every short key through depth thirteen. Independent replay covers
all shifts on 601,025 of the 1,234,702 new keys at thirteen. The second
seven-turn comparison retains three native-only and six GPU-only keys.
All recorded GPU histograms pass the census checks.

[NineRoutes.checked](lean/Fto/NineComplete.lean) completes the
nine-turn difference table. Lean checks the 255,965 stored pairs and
their expansion to 6,195,121 ordered pairs across 11,520 corners. The
full build passed 2,731 jobs. The completeness theorem uses only propext,
Classical.choice and Quot.sound.

[Source compression](upper/results/orbit-compare.log) preserves every
lifted destination through eight moves and the complete seven-turn
depth-13 GPU output. The [nine-turn pass](upper/results/orbit9-14-families.log)
leaves 3,778,612,369,184 short positions at prefix depth fourteen. The
eight-turn depth-fifteen run leaves 973,573,390,624.

[SharedRoutes](lean/Fto/SharedRoutes.lean) checks all 669 shared
finishes within 22 and all 4,230 starting words within 32. The full
build passed 2,733 jobs. The [external comparison](upper/results/seven16-check.log)
found exactly these starts with both transfer methods. They are all
members of the earlier 13,410 direct list.

[EntranceStep](lean/Fto/EntranceStep.lean) reduces the two entrance
comparisons to one inclusion on oriented positions. All 50 representative
checks passed in all 576 frames. The full build passed 2,841 jobs.
The single-checkerboard inclusion and both finish bounds remain premises.

[Forty signatures](upper/results/fold40-check.log) cover 1,882,575,360
starts under the external transfer checks. The same 4,230 direct cases
remain. The compressed join matches the expanded census at 32 and 40.
[ManyRoutes.beyond](lean/Fto/ExtendedRoutes.lean) proves the conditional
incidence inequality for arbitrary cutoffs. [LongFamily](lean/Fto/LongFamily.lean)
reduces the 23-move obligation to keys outside a verified list, with a
5,913,600-key universe. The full build passed 2,845 jobs.

[ReturnComplete](lean/Fto/ReturnComplete.lean) verifies all shifts of
1,716,798 distinct short keys, leaving at most 2,348,802 exceptional keys.
The new [274 groups](upper/results/ret7-groups.log) cover all 2,442,080
previous tail obligations. The full build passed 3,583 jobs. The new
theorems depend only on propext, Classical.choice and Quot.sound.

The [ten-turn table](upper/results/orbit-jumps10.log) adds 541,459,536
first returns, stored in 30,250,410 entries. All earlier paths match the
seven- and nine-turn tables. [Nine-turn depth fifteen](upper/results/orbit9-15-families.log)
leaves 755,898,884,760 positions on eleven labels. The exact shift check
leaves twelve of the 4,230 previously solved starts.

The [mixed-depth comparison](upper/results/mixed-check.log) accounts for
all 41,153,495,040 (11,10) and (10,11) positions under the external search
assumptions. One retained miss maps to a checked 32-turn solution.
[Fold.expand](lean/Fto/Fold.lean) proves the twelve-rotation reduction.
[Mixed.reduce32](lean/Fto/Mixed.lean) handles both orders given a single
comparison, verified transfers, the 23-turn finish and the (10,10) case.
The full build passed 3,587 jobs.

The [overlap audit](upper/results/layers.log) gives 379,425,600,000
distinct fixed-corner starts across the mixed, sum-48 and minimum-through-11
searches including the direct controls. Every minimum layer had empty
residuals. The union check replays the twelve earlier 32-turn solutions.
The marginal counts and transfer results remain external.

[Thirteen.census](lean/Fto/ThirteenClosure.lean) certifies at least one
anchor for 2,893,661 distinct short keys and bounds the complement by
1,171,939. The [five-stream union](upper/results/thirteen-pages.log) uses
257 sorted pages. The kernel checks the 2,489-tail reduction for the
1,176,863 new keys. The complete build passed 4,325 jobs.

[Spatial.routing](lean/Fto/Spatial.lean) proves corner routing independent
of the base. The [spatial comparison](upper/results/spatial13.log)
reproduces the mixed and sum-32 residuals and finds no misses at minimum
12 or 13. The audited union is 1,432,744,035,840 starts. The full Lean
build passed 4,327 jobs. The search still uses external tables.

[Uniform.uniform32](lean/Fto/Uniform.lean) reduces a whole projection
to 960 sieves on relative permutations. The complete build passed 4,329
jobs. Of [128 sampled slots](upper/results/uniform15.log), 125 passed
directly and the [other three](upper/results/uniform-refine.log) passed
after actual lift checks. The database and computations remain external.

[LongFamily.census](lean/Fto/LongList.lean) verifies 1,901,840 distinct
keys on the other sixteen labels at budget 23. The kernel bounds exceptional
long keys by 4,011,760. The [replay histogram](upper/results/long23-pages.log)
agrees with the GPU. The full build passed 4,679 jobs.

[Minimum fifteen](upper/results/spatial15.log) brings external coverage
to 3,611,721,346,560 starts. [Nine-turn depth sixteen](upper/results/orbit9-16-families.log)
leaves 184,078,938,424 unchecked positions on the eleven short shapes.
All 4,230 earlier direct cases pass the new pointwise test. The nested
census checks passed through ten-turn depth fourteen.

[Transposed.uniform32](lean/Fto/Transposed.lean) proves the sufficiency
of 30-word intersections. The full Lean build passed 4,681 jobs. All
[5,014 intermediate counts](upper/results/check-uniform.log) matched across
the two CPU methods and CUDA. The [first block](upper/results/block0.log)
has 30,229 passes and 2,539 open slots under the database assumptions.

[Refinement.refined32](lean/Fto/Refinement.lean) permits an independent
route for each remaining lift. The full Lean build passed 4,683 jobs.
The [first two blocks](upper/results/refine01.log) give 65,150 of 65,536
slots with empty residuals using the external tables. The transfer files
are checked against the plans and the GPU counts.

[DuoCensus.verifiedCensus](lean/Fto/DuoCensus.lean) adds 41,217
two-anchor keys. Lean now checks 1,758,015 distinct short keys at 22
for every shift. At most 2,307,585 distinct keys can be exceptional.
The full build passed 4,735 jobs. The three new root checks list only
propext, Classical.choice and Quot.sound.

[The symmetry count](upper/UNIFORM_MASS.md) converts partial slot lists
to overlapping two-sided coverage and subtracts the earlier comparisons.
[Seven blocks](upper/results/refine06.log) passed 228,573 of 229,376
slots. The [audited union](upper/results/mass06.log) under the external
assumptions is 10,084,622,503,472,640 of 1,155,720,372,584,474,880
difficult starts. Counts use both checkerboards and 960 fixed corners.

[AllShapes](lean/Fto/AllShapes.lean) permits any shape certified at
22. [Captured](lean/Fto/Captured.lean) reduces the two refinements to a
list of distinct marked pairs and a checked upper count. The full build
passed 4,739 jobs with only the standard axioms in the five new checks.
[The first ten blocks](upper/UNIFORM_REFINE.md#pointwise-finishes)
passed all 327,680 slots with 17,485 individual fallback checks.
The [external union](upper/results/fullmass09.log) covers
19,928,692,000,627,200 difficult starts. The independent nested census
also passes through [ten-turn returns at prefix depth fifteen](upper/results/orbit10-15-families.log).

[The product graph](lean/Fto/ProductGraph.lean) reduces the closure
premise to independent centre and edge tables. [ResidualGraph](lean/Fto/ResidualGraph.lean)
allows the same checkerboard classifier on both sides with a shared
deferred list. The kernel checks the [actual GPU corner permutation](lean/Fto/CornerOrder.lean)
and multi-anchor intersection rules. The full build passed 4,761 jobs.
All 589,824 initial slots passed under the external assumptions with
[a combined count](upper/results/fullmass017.log) of 41,957,737,409,088,000.
All [248 slots with 16–19 signatures](upper/results/thin19-test.log)
also passed in a separate overlapping test.

The [concrete classifier](lean/Fto/Downhill.lean) now covers every
reachable position on both sides. Lean checks 22,336 centre transitions,
the parity-sensitive edge decoder, the 27 target correspondences and
the two-sided join for 18 exceptional slots. All 4,841 build jobs passed.
[The first 26 blocks](upper/results/fullmass025.log) cover
66,742,070,383,848,960 difficult starts under the external assumptions.

[Reduced32](lean/Fto/Reduced32.lean) eliminates target zero.
All 4,851 Lean jobs passed. Of 9,609,600 nonzero ring keys, 3,386,069
have a full finish in at most 23. A further 1,135,646 require at most
32 individual shifts each. The external [scan](upper/results/descent.log)
finds a descending move for every shallow nonterminal, and the
[host checker](upper/results/check-actions.log) verifies the physical
transition factors. The [first 33 blocks](upper/results/fullmass032.log)
cover 87,916,954,143,628,800 difficult starts under the external checks.

The [universal tail tests](upper/README.md#can-the-32-farthest-shifts-be-shortened-universally)
found no shortcut as a permutation on all 60 sites. The new packed
two-anchor criterion for 23 passed Lean. Independent searches through
[block 40](upper/results/fullmass040.log) cover 112,265,564,338,275,840
difficult starts under the external assumptions.

[SecondCensus](lean/Fto/SecondCensus.lean) checked 213,905 additional
keys at 23, raising the nonzero all-shift count to 3,599,974. It limits
the remaining tests on thirteen-turn anchors to 29,495,712 individual
offsets. All 5,095 Lean jobs passed. Repacking the GPU ranks reproduced
the CPU residues byte for byte. The [first 49 blocks](upper/results/fullmass048.log)
cover 137,178,755,526,458,880 difficult starts under the external assumptions.

[Rescoring 93,260,887 retained witnesses](upper/results/rescore9-check.log)
reproduced the depth-16 partial counts at 22 and measured 9,273,443
nonzero keys covered at 23 outside Lean. There are 336,157 open keys.
The [first 57 blocks](upper/results/fullmass056.log) cover
159,955,290,494,876,160 difficult starts under the external checks.

[BitDownhill](lean/Fto/BitDownhill.lean) now reduces the full shallow
premise to comparisons of packed ranks with edge permutations verified
by [BitPhysical](lean/Fto/BitPhysical.lean). [MixedCheck](lean/Fto/MixedCheck.lean)
combines 13- and 14-turn anchors at budget 23. All 5,121 Lean jobs passed,
with the concrete network and rank checks still outstanding. The
[first 73 blocks](upper/results/fullmass072.log) cover
206,633,497,529,111,040 difficult starts under the external checks.

[RouteCompose](lean/Fto/RouteCompose.lean) reduces all 22,336 edge
transitions to 21 primitive permutations. The [direct example](lean/Trials/EdgeRoute.lean)
passed for the full 2,956,800-index row of one move. The first four
primitive networks also passed. All 5,129 library jobs passed. The
[external first row](upper/results/edge-row0.log) had no missing descent.
The [first 97 blocks](upper/results/fullmass096.log) account for
271,239,853,972,354,560 difficult starts under the external checks.

The [mixed checker](lean/Fto/MixedCensus.lean) merges the two witness
types before counting. A trial passed on 9,898 keys. The kernel build
passed 5,133 jobs. The [113-block rank-ten tally](upper/results/fullmass112.log)
covers 315,155,751,728,785,920 difficult starts under the external checks.

[DeepUniform](lean/Fto/DeepUniform.lean) proves forward scatter and
sufficiency of the survivor test. The library passed 5,135 jobs. The
[sticker audit](upper/results/audit-products.log) verifies 322,560
spatial corner products. The external [121-block tally](upper/results/checkpoint120.log)
is 337,498,965,675,901,440 difficult starts.

[FourteenTail](lean/Fto/FourteenTail.lean) and [ExtendedFinish](lean/Fto/ExtendedFinish.lean)
combine the 2,489-shift check with the 32-turn reduction. The full
library passed 5,139 jobs. The [ten-turn return rescore](upper/results/rescore10-check.log)
leaves 248,901 nonzero keys and 69,210,857,869 weighted starts at budget
23. The separate [129-block tally](upper/results/checkpoint128.log)
covers 358,766,021,807,654,400 difficult starts under the external checks.

[ShortPaired](lean/Fto/ShortPaired.lean) raises the Lean census to
4,113,044 distinct nonzero keys solved in 23 at all shifts. The main
build passed 5,361 jobs. [DeepRows](lean/Fto/DeepRows.lean) checks
the mask/exception split. The [145-block audit](upper/results/checkpoint144.log)
leaves one listed exception and covers 400,279,439,055,283,200 difficult
starts under the external assumptions.

[Verified primitives](lean/Trials/Primitives.lean) supply the physical
action on all 22,336 transitions. [Row zero](lean/Trials/RowZero.lean)
passed the kernel. The independent host audits passed for the ordinary
steps and both jump tables. [161 blocks](upper/results/checkpoint160.log)
cover 434,979,258,418,920,960 difficult starts under the external checks.

**Completed.** The [row runner](upper/scan_rows.py) checks each move
in the kernel and reuses the binary rank inputs. Rows 1 through 10
passed in addition to row 0. At [185 blocks](upper/results/checkpoint184.log),
6,062,079 slots passed and the sole residual belongs to the deferred
list. All 330 complete rows matched the independent high-rank mask.

**Completed.** The mixed-list join passed the kernel build (5,363 jobs).
The [GPU primitive check](upper/results/audit-q8.log) and the
[relative group audit](upper/results/relative-audit.log) passed. Through
[201 blocks](upper/results/checkpoint200.log) the external tally reaches
533,927,302,464,821,760 difficult starts, with no unlisted residual.

**Completed.** [Trapezoid domain inclusion](lean/Fto/Trapezoid.lean)
passed the kernel build (5,365 jobs). The 27 labels, including all
cyclic edge relabellings, meet the published entrance rule. The 23-turn
bound itself remains external on this route. The [217-block checkpoint](upper/results/checkpoint216.log)
has 7,110,655 successes and one listed residual.

**Completed.** The physical decoder and corner decomposition
[passed 5,377 Lean jobs](upper/results/decode-lean.log). The scalar
Rust check matched all 133 sampled counts over 32 blocks. Through
[225 blocks](upper/results/checkpoint224.log) 7,372,798 slots passed
and both residuals are listed exceptions.

**Completed.** [PairedCensus](lean/Fto/PairedCensus.lean) now proves
5,069,751 distinct nonzero keys at 23 with at most 32,060,864 shift
tests left on the 13-turn pages. The 6,245-job build includes the
[route transfer](lean/Fto/RouteAction.lean). Through [249 blocks](upper/results/checkpoint248.log)
the external count reaches 637,375,305,359,116,800 difficult starts.

**Completed.** The [accelerated row preparation](upper/fast_prepare.c)
uses four bit planes at once. The unchanged kernel checks cover rows
0 through 70. [265 external blocks](upper/results/checkpoint264.log)
account for 670,713,574,708,800,000 difficult starts. All 480 complete
rows match the high-slot masks, counting two listed exceptions separately.

**Completed.** [Slot 31](lean/Fto/Slot31.lean) has all twenty
ten-turn routes proved for all 81 lifts and every legal completion.
The [6,249-job build](upper/results/route-full.log) includes the
reflected corner pairing. [Header reconstruction](upper/results/headers280.log)
matched both failure sets and the corner columns through block 280.

**Completed.** [RouteClass](lean/Fto/RouteClass.lean) uses one projected
trace per word for every lift. Both versions of the slot 31 plan agree
in the [6,259-job build](upper/results/compact.log). Standalone replay
checked 638,337 gathers in the first two example files. Through
[329 blocks](upper/results/checkpoint328.log) 10,780,670 slots passed
and two listed cases were deferred. All 603 completed rows agree.

**Completed.** [GroupedSieve](lean/Fto/GroupedSieve.lean) proves the
eight-corner filter preserves both the exact hits and their count under
the 960-column permutation. The [6,265-job build](upper/results/grouped-lean.log)
passed. At [361 blocks](upper/results/checkpoint360.log) 11,829,245
slots passed and three were deferred. All [664 complete rows](upper/results/deep360.log)
matched with no other missing slots.

**Completed.** The [6,271-job build](upper/results/physical-replay.log)
checks the sticker and native move correspondence, packed failure masks
and the implication from grouped counts and refinements to a fibre
bound. The [depth-12 trace](upper/results/stage12.log) reproduced the
original scores and verified 4,993,962 witness words. Direct replay
matched [1,281,948 entrance words](upper/results/bind2.log) in the
first three plan files.

**Completed.** At [417 blocks](upper/results/checkpoint416.log),
13,664,253 slots passed. Three listed slots were deferred, with [769
complete rows matched](upper/results/deep416.log). The two-sided tally
was 926,297,420,963,051,520 of 1,155,720,372,584,474,880 deep starts.
[Flexible](lean/Fto/Flexible.lean) allows variable entrance lengths and
reference radii. The [native replay](upper/results/both417-native.log)
checked 36,130 opposite entrances and [Lean](upper/results/flex-verified.log)
checked the remaining 333 solution words. The 23-turn terminal input
and the global instantiation of the fibre certificates remain open.

**Completed.** [MixedVerified](lean/Fto/MixedVerified.lean) establishes
6,023,358 distinct keys with a 23-turn finish. Only 1,545,440 candidate
shifts remain on the two 13-turn catalogues. The independent terminal
proof also needs coverage outside those lists. The [6,795-job build](upper/results/mixed-final.log)
passed. The [449-block external check](upper/results/checkpoint448.log)
matched 831 rows. [270,406,300 entrance words](upper/results/routes417.log)
through block index 416 have been replayed against the native model.

**Completed.** [Independent CPU descent](upper/results/native-rank.log)
matched all Lean seed slots and discharged the rank decrease test
externally on all 4,102,607,604 positive shallow slots. [The joint
matrix](upper/results/matrix.log) confirms a 164.56-fold reduction
from allowing either face class at 32. The [481-block checkpoint](upper/results/checkpoint480.log)
covers 87.20% of the two-sided deep starts under the external assumptions.
All 891 complete rows agree. A separate all-shape test of all 63 slots
with at most 15 signatures left exactly the listed 15 rank-ten slots.

**Completed.** [Depth-16 replay](upper/results/stage16.log) recovered
160,324,319 physical words and verified 8,298,487 full keys. A second
CPU pass checked every word again. [Two-sided replay](upper/results/choice481.log)
saved 98,315 moves across 36,802 residual starts. Replacing 167 long
words gave a [kernel-checked 31-turn bound](lean/Fto/FlexibleLimit.lean)
on that list. The [6,805-job build](upper/results/tight481-lean.log)
passed. The [513-block checkpoint](upper/results/checkpoint512.log)
covers 90.26% of the difficult starts and matches 951 complete rows.

**Completed.** [Certified.solved31](lean/Fto/Certified31.lean) covers
the symmetry images of the original 157,254 representatives at 31.
[The 6,833-job build](upper/results/tighter-final.log) passed. The
[separate pilot](upper/THIRTY_ONE.md) verified 285,640 physical words
on the subset outside the 8+23 shortcut in a draw of 1,048,576.
At [561 blocks](upper/results/checkpoint560.log), 93.87% of the difficult
set for 32 is covered under external checks. All 1,041 complete rows
match. The [timing sample](upper/results/primary-timing.log) spans
24 blocks and excludes the follow-up pass over their 572 open slots.

**Completed.** [The focused Lean build](upper/results/lean-census32.log)
checks the conditional theorem Trapezoid.census32 in 674 jobs. Its import
closure went from 1,728 to 336 files. [The H200 run](upper/REPRODUCE.md)
reconstructed the [trace](upper/results/rebuild-orbit32.log), replayed
all [160,324,319 words](upper/results/independent-orbit32.log), regenerated
the [native entrance table](upper/results/regenerate-map.log), and matched
[all 25,085,166 starts](upper/results/check-starts.log). The fresh
[409-block checkpoint](upper/results/checkpoint408.log) covers 79.25%
of difficult starts under the external assumptions. The separate
[nine-turn pilot](upper/THIRTY_ONE.md) checked the same 4,096 rank-nine
slots with two refinement limits.

**Completed.** The [final external census](upper/results/run32/summary.txt)
matched all 1,396 rows in 766 blocks. All 25,085,151 ordinary rank-ten slots
passed. The remaining 15 coincide with the fixed exceptional list, which
joins with the three rank-eleven slots in Lean. The weighted remainder
is zero. The argument for 32 uses the published 23-turn finish and the
native computations in [the evidence ledger](upper/STATUS.md).

**Acceptance checks.** Replay of 496,473,347 entrance words and 160,324,319
reference words passed. The 97 follow-up groups matched a second GPU kernel.
The [compact checker](upper/reconcile32.py) reconciled 112,691 occurrences,
including 2,330 duplicates, to all 110,361 distinct Lean starts and solutions.
The focused [Run32 build](upper/results/run32/finallean.run) passed 692 jobs.

**Publication.** The [report](upper/FTO-32.md) and [PDF](upper/FTO-32.pdf)
include the full phase-one histogram, the attributed radius-one distribution,
the individual solution lengths and the history through 32. The report
distinguishes finite checks in Lean from claims about the external searches.

**Verification before publication.** The [72-sticker replay](upper/results/stickers32.log)
reconstructed the trapezoid target from geometry. Each of 110,361
distinct positions reached it after ten turns and solved by turn 32.
A second [raw partition check](upper/results/verify-archives32.log)
matched the ranks, 863 plan sequences and all 5,663 file digests.
Rebuilding the native descent checker locally gave a byte-for-byte
match to the H200 result across all 1,396 rows. These checks share
the reported GPU counts and the external 23-turn input.

**In progress.** The [final theorem](lean/Fto/Run32.lean) makes the four
external hypotheses explicit. An independent all-Lean proof remains open.

**Next.** Reproduce the external result from fresh inputs and narrow the
gap between the native slot tests and the formal partition. The earlier
uniform 22-turn target tests below are alternative sufficient conditions.

## Alternate-face coverage

**Completed.** The [native Lean orbit theorem](lean/Fto/Coverage.lean)
recognizes an A orbit and bounds the distance inside one by 11. The
[13-turn computation](upper/results/anchors13.log) covers 68,295,961,973,774
target states at total cost at most 22. An independent ten-turn check found
no improvement for the 32 exceptional A shifts in isolation.

**In progress.** Test longer and alternative paths. The unresolved sets
of different searches overlap and must be intersected in one frame.

**Next.** Quantify the benefit of keeping several witnesses per orbit and
check the resulting intersections independently.

**Acceptance checks.** The two CPU traversals agreed on every depth-13
coverage total. All 115 Lean build tasks passed. The enumerations are
external to the kernel and the global bound of 32 is open.

## GPU coverage and search limits

**Completed.** [GPU intersections](upper/README.md#gpu-intersection-experiment)
with at most 96 anchors through 15 turns cover 126,564,318,476,205 target
positions in 22. [Multi.lean](lean/Fto/Multi.lean) proves a conservative
intersection theorem in the native model. The normalizer and move-map
experiments bound two proposed symmetry shortcuts.

**In progress.** Search through 16 turns and test first-return words
that temporarily leave the target.

**Next.** Compare runs with and without paths outside radius one on
the same exact target set.

**Acceptance checks.** The Lean build passed 117 tasks. The GPU tallies
pass `python3 upper/check_census.py`. CPU sample replays cover six
orbits for each nontrivial minimum anchor length in each multi log.
The 22-turn finish and the global 32-turn theorem remain open.

## First returns and published examples

**Completed.** Counting only reported 23-move certificates in the two
deepest target layers and depth (11,10) on the exceptional side gives a
conditional upper limit of 369,350,788,800,281,097 outside 32. Lean checks
the inequality and two published example solutions. Short first returns
now allow words that leave radius one in the 12-turn anchor experiment.

**In progress.** Compare exactly matching word budgets at length 13.

**Next.** Extend the excursion comparison to longer GPU prefixes.

**Acceptance checks.** The Lean build passed 119 jobs. The native example
translation agrees on both words and the respective orbits of 3 and 48.
The first-return generator checks all one-step transitions from all 37,260
configurations and the endpoints of every lifted return. These additions
do not prove the global 32-move result.

## Physical quotient and ten-label reduction

**Completed.** Verified the raw physical projection and the 81 edge lifts
in Lean. [Slots.reduce32](lean/Fto/Slots.lean) permits duplicate storage
slots for an orbit. The [ten-label theorem](lean/Fto/Direct.lean) and a
32-move kernel replay checker are available. With one short excursion the
13-turn CPU traversal covers 86,847,024,400,278 targets within 22.

**In progress.** The 100,540 direct representative searches continue.
The reduced-slot incidence data and the universal finish remain open.

**Next.** Compare multi-anchor GPU counts with the CPU first-return
experiments, and measure the cost of packed versus batched direct replay.

**Acceptance checks.** All 125 Lean build tasks passed. The packed replay
passed for the first 64 cached representatives. Compressed coordinate proofs
do not validate the external lookup tables.

## Lower-bound status

The solver foundation is working. One recorded result from the earlier campaign is:

```text
lower_bound_gpu_beam_3050_20260505_183244_top01_lower21
proved no solution through depth 20
therefore verified lower bound >= 21
nodes searched: 31,500,033,706,264
time: 177,026,470 ms, about 49.2 hours on RTX 3050
proof report: data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl
case file: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
```

The active search direction is bridge-aware GPU candidate generation followed
by threshold-gated deep verifier probes. The current 3050 campaign path uses:

```text
gpu-rank-beam
full edge PDB
all 8 center-bridge PDBs
unique 2-ply beam expansion
orbit conflict candidate scoring
edge-neutral stabilizer macro mining
optional macro mutation in candidate search
periodic depth-16/17 top-candidate probes
ntfy.sh proof milestone alerts
web monitor campaign/probe/certified-progress summary
```

Verifier throughput work has started. IDA* now reuses child heuristic values
computed during move ordering, prunes ordered children before recursive entry
when a bounded admissible heuristic already exceeds the remaining depth, and
lets GPU-prefix verification skip CPU projection scoring for prefixes already
rejected by GPU edge/bridge scores. GPU-recursive verification also keeps
prefix survivors as compact references instead of rebuilding heap-backed prefix
move vectors at every depth. The verifier also canonicalizes adjacent commuting
opposite-face turns (`R/BL`, `L/BR`, `U/D`, `F/B`) by keeping one face-ordering,
and the 3050 GPU-recursive default depth is now 12 after benchmark tuning.
GPU-recursive batches now reuse CUDA work buffers, carry precomputed edge and
center-bridge ranks through split generation into the suffix kernel, avoid
rebuilding split child states for move ordering, and use an automatic
checkpoint cadence that avoids forcing tiny GPU batches unless explicitly
requested with `--checkpoint-survivors`. The CUDA suffix kernel can now be
compiled/run up to depth 14, but the current 3050 default remains depth 12
because depth 14 regressed lower18 benchmarks while remaining useful to test on
target-depth-20/lower-21 shapes. The GPU suffix path now has an opt-in
compatibility fallback (`--gpu-legacy-heuristic`) and otherwise evaluates the
same enabled projection stack as the CPU for suffix pruning: edge, vertex,
center orbit, center pair, and center bridge. It also prunes each child inside
the CUDA suffix search when the enabled projection heuristic cannot fit in the
remaining depth. A tuning flag, `--gpu-child-prune-max-remaining N`, can limit
that child pruning to shallow remaining depths for experiments. Proof rows and
benchmark output report the GPU heuristic stack, child-prune threshold, and
child-prune counters so wall time can be judged against real pruning work, not
raw node count alone. Active-depth verification can also append a
branch ledger JSONL (`--branch-ledger-out`, defaulting beside `--proof-out`) so
completed survivor ranges are durable audit records instead of only a single
moving checkpoint. The verifier auto-loads the conventional local PDBs
(`data\edge_full_3050.pdb` and the 8 standard bridge tables) when present; use
explicit PDB arguments or `--no-default-pdbs` to override that behavior.
At startup it prints immediate lifecycle lines to stderr (`verifier_start`,
`verifier_pdbs`, `verifier_gpu`, and `verifier_case_start`) so console runs
show that the verifier actually started and whether it resumed checkpointed
work, without contaminating JSONL proof output.
For repeated deep probes of the same scramble, `fto_verify_cases` supports
`--start-depth N --assume-no-solution-through N-1` so a depth-20 attempt can
rely on an existing proof through depth 18 instead of rerunning it.
It also writes an automatic sidecar verifier checkpoint when `--proof-out` is
set. The default checkpoint path is `<proof-out>.checkpoint.jsonl`; after each
fully completed no-solution depth, the checkpoint records the completed depth
and node counts. During GPU-recursive verification it also records completed
survivor-prefix chunks within the current depth, guarded by prefix depth and
survivor count so changed verifier knobs do not skip mismatched branch sets. If
the desktop restarts before the final proof report is written, rerunning the
same verifier command resumes from the checkpoint unless
`--no-resume-checkpoint` is supplied.
For lower22-shaped tuning, `fto_verify_cases` now supports
`--max-active-survivors N`. This is an explicit bounded benchmark mode for
GPU-recursive verification: it completes only the first N active-depth survivor
prefixes, writes normal checkpoint/metrics/branch-ledger sidecars, reports the
case as `status=partial`, and never claims a completed proof for the active
depth.

Verifier benchmarking should use the compiled verifier directly or a local
operator harness outside the tracked source tree. The 2026-05-19
lower22-shaped bounded benchmarks are the current serious 3050 baseline: use
`--gpu-prefix-depth 5 --gpu-recursive-depth 12 --gpu-recursive-batch 262144
--gpu-legacy-heuristic` for deep verifier probes unless a fresh benchmark says
otherwise. The best four-survivor
bounded sample used automatic checkpoint cadence and completed in about 64.2s
wall / 51.7s case time; forcing `--checkpoint-survivors 1` was slower and
should be reserved for resume smoke tests, not production.

## Essential Rules

- Regular centers are identical by color. Do not drift into labeled-center FTO
  unless explicitly scoped.
- Projection heuristics combine with `max(...)`, not `sum(...)`, unless there
  is a formal cost-partitioning proof.
- Generated tables, proofs, candidates, checkpoints, and logs belong under
  `data/` or generated case paths, not as hand-maintained source.
- The project is currently proving lower bounds for individual candidates, not
  a global God's-number upper bound.

## Doc Map

- [docs/architecture.md](docs/architecture.md): state model, moves,
  coordinates, PDBs, IDA*, and GPU/CPU responsibilities.
- [docs/progress.md](docs/progress.md): compact progress ledger, verified
  results, active work, and blocked milestones.
- [docs/workflows.md](docs/workflows.md): build/test commands, monitor command,
  candidate/proof pipeline, and current 3050 campaign command.
- [docs/cloud-gpu-vm-setup.md](docs/cloud-gpu-vm-setup.md): Linux GPU VM
  build, artifact-copy, and benchmark instructions for rented cloud hardware.
- [docs/gpu-candidate-search.md](docs/gpu-candidate-search.md): current GPU
  candidate search design, beam modes, probe gating, and performance signals.
- [docs/orbit-based-strategy.md](docs/orbit-based-strategy.md): practical
  orbit-coordinate ideas for stronger candidates, macros, phases, and future
  bucket proofs.
- [docs/artifacts.md](docs/artifacts.md): artifact layout, metadata, manifests,
  handoff expectations, and notable generated files.
- [docs/proof-strategy.md](docs/proof-strategy.md): long-term lower-bound and
  eventual coset/bucket upper-bound proof strategy.
- [docs/fto-case-verification-strategy.md](docs/fto-case-verification-strategy.md):
  current individual-case verifier design, checkpoint/resume model, GPU split,
  bottlenecks, and improvement questions.
- [docs/app-handoff-report.md](docs/app-handoff-report.md): single-file
  technical report describing how the app works end to end, intended as context
  for another AI agent or engineer to reason about improvements.

## Distributed Verifier Coordination (new)

A lightweight facilitator service now exists at `tools/fto_distributed_facilitator.py`.
It is intended to run on a small VM and coordinate verifier batch leasing across
many Linux/Windows GPU workers. It also exposes a monitor-focused overview API
for active workers, worker-to-batch assignment, GPU hardware labels, per-worker
batch rate, and overall campaign throughput. The facilitator persists its
campaign cursor, active leases, completed batches, and worker status to
`data/facilitator_state.json` by default so VM restarts do not rewind batch
assignment. The monitor surfaces active work separately from completed
throughput, including the claimed batch, elapsed lease time, case file, case
shard, and verifier flags, so long-running lower-bound batches remain visible
while they are still in progress. Its headline progress cards count running
leases as active progress and show `Working` instead of a zero completed-batch
rate when a long batch is active but has not produced a completed-batch rate
yet.

Campaign state now also carries the release-facing objective, target depth,
batch bundle size, stop-on-solution policy, and next-scramble depth. Production
facilitators should describe the current work as finding or proving the target
depth, such as "Finding a solution at depth 22", instead of exposing only an
opaque batch window. New workers can claim a bundle of batches in one request
(`batch_ids` plus `case_batch_indices`) while older workers remain compatible
with the first `batch_id`. Workers report solution findings from verifier JSONL
back to `/api/batches/complete`; when `--stop-on-solution` is enabled the
facilitator halts that scramble, records the finding, and advertises the next
action as configuring a new depth-18 scramble.

The release-facing worker is `fto_client_app`. Binary users download a GitHub
Release zip and open that app. Source users run `make.bat` on Windows or
`make.sh` on Linux, then open the built app. The app owns PDB preparation via
`fto_prepare_pdbs` and then launches `fto_facilitator_worker`. The default
facilitator URL is hardcoded as `http://165.227.205.143` for release users,
while local testing can still override it. The worker gets case file, shard
count, shard index, and verifier flags from facilitator job claims. The app
keeps retrying once per minute when the facilitator is unavailable or out of
jobs, and it persists its last started facilitator so reopening the UI resumes
the worker automatically. The facilitator also reissues an existing claimed
batch to the same worker after a client restart, letting `fto_verify_cases`
resume from its checkpoint instead of waiting for lease expiry or moving to a
different batch. The client UI now exposes structured worker telemetry above
the logs: current batch, current verifier case, elapsed time on the batch,
recent local batch throughput, host/OS/CPU-thread hardware details, and a
history of recently completed batches with case files and proof paths. The
local throughput card is scoped to completed batches for the active case file
so older smoke/throughput batches are not confused with the current lower-bound
campaign. Built
binaries and release zips are generated artifacts and must not be committed.
GitHub release bundles are CPU-only for hosted-runner portability; CUDA remains
enabled by default for source builds.

The active public facilitator should not use `tests/cases/shallow_cases.txt`
for production work. Its current lower-bound job should use
`tests/cases/current_lower_bound_ladder.txt` as a single campaign batch
`0..0` with verifier flags
`--start-depth 21 --assume-no-solution-through 20 --gpu-prefix-depth 5
--gpu-prefix-batch 262144 --gpu-recursive-ida --gpu-recursive-depth 12
--gpu-recursive-batch 262144 --gpu-legacy-heuristic`. This starts from the
previously certified lower21 candidate and attempts to prove lower22, then
lower23, lower24, and lower25 for that same scramble unless a solution is found
at one of the target depths.

## Near-Term Priorities

1. Preserve the completed lower21 proof artifacts and regenerate the handoff
   manifest so the proof, case, PDBs, and bridge tables are checksum-addressed.
2. Prepare a lower22 case only after confirming it uses the exact same
   candidate that proved lower21, then benchmark lower22-shaped work before
   launching a multi-day proof.
3. Treat `--gpu-legacy-heuristic` as the production verifier baseline for deep
   lower-bound runs until staged/lazy GPU projection pruning beats it on wall
   time. The full GPU projection child-pruning path reduced counted nodes, but
   remains slower on the current lower22-shaped one-survivor benchmark because
   each child is more expensive to score.
4. Before attempting lower bound 22, checksum the lower21 proof artifacts,
   derive the lower22 case from the exact same candidate, and use the current
   bounded benchmark winner unless a larger sample changes the result:
   `--gpu-prefix-depth 5 --gpu-recursive-depth 12 --gpu-recursive-batch 262144
   --gpu-legacy-heuristic`.
5. If candidate quality stalls, build stronger projections/PDBs instead of
   only increasing GPU throughput.

## Acceptance Checks

Use these after implementation changes:

```text
make.bat
build\fto_tests.exe
build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
```

## Subgroup coverage milestone

**Completed.** Lean checks all subgroup rows, the 32-code remainder,
the two-anchor criteria and their connection to all 60 native sites.
A separate search covered 37,472,956,107,468 trapezoid positions within
22 turns. The TNoodle-style first-step maximum is seven even with free
choice of colour and compatible frame.

**In progress.** Longer prefixes, smaller residual sets and the extended
direct-certificate run.

**Next.** Intersect unsolved sets across alternate first-phase routes,
and certify the remaining position classes.

**Acceptance checks.** The Lean build passed 113 jobs including
`Fto.HA.sparseAnchor`, `Fto.bridge` and the two conditional reductions.
See [the proof guide](lean/README.md) for reproduction. The diameter
target remains open.
