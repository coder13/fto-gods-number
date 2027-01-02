# Disjoint two-checkerboard coverage within 23 moves

Lean theorem CheckerRectangle.result certifies 7,578,427,392,000
goal-rotation classes within 23. The count is internal to this region.
No historical union or full-symmetry novelty is claimed.

Start at solved or after a single B turn. Allow an arbitrary A sequence
at a prescribed four-trit edge offset, followed by arbitrary B turns
and a goal rotation. A turns cost at most 11 by the two-entry theorem
with one adjacent entry. B costs at most another 11 by the same
argument. The root costs at most 1. This budget uses existence of
short solutions, irrespective of the lengths of the generating sequences.

The twelve ordered pairs at A tip sites in center layer 2, indexed by
i and flip i, distinguish every tip at each of the nine starts. A
moves carry both entries together. Equal edge rows force any B alignment
between two A endpoints to have zero frame rotation and zero B edge
offset. It therefore fixes that center layer pointwise. The ordered
pairs recover the A corner action. For a fixed A edge offset, every
one of the 11,520 corner actions is attainable, so these give distinct
complete B blocks. If a pair repeats, this argument fails. A tie in
the edge signature also requires a separate comparison or dropping
the repeated signature. The generator retains 705 of 729 inputs.
Each retained input has a different signature, hence occupies a
different edge group.

Each selected group contributes 11,520 of its 136,604,160,000 blocks.
The 705 groups are among the 246,400 physical groups modulo rotations.
They are not counted modulo the further 24 relabelings. The separate
native count of 10,568 group orbits uses those relabelings.

RectangleResidual.rest reduces upper 23 to all legal positions for
which hit fails. The exact complement contains 31,408,133,371,616,452,608,000
goal-rotation classes. Membership is existential over an A sequence
and then uses the verified block comparator. For a transfer example,
native forward scramble 30215346 has seed 3, A path 0215 (trit index
40), B path 346 (index 31), frame 0. sampleHit verifies membership.
Appending 0 gives a native miss despite an easy nine-turn inverse.

Regenerate RectangleData.lean with global_checker_rectangle_data.py.
Compile CheckerRectangle, RectangleInputs, RectangleData and
RectangleResidual in order. All printed dependencies are among
propext, Classical.choice and Quot.sound.

The separate global_checker_rectangle_membership.py implements a
fast native inversion on legal states. Match the edge signature, recover
the B trits and frame from the edge pullback, undo both, undo the A
trit action on the observed center palette, then recover the A
edge-fixing action by that palette. Remaining ordered corner tags
determine the B edge-fixing action. Require exact agreement at all
60 sites. Native lookup tables are not kernel-linked. The timed local
control took about 0.09 s setup and 0.016 s to recover 705 planted
positives. All 705 additional same-edge, same-corner center mutations
were rejected. These are controls, not an estimate of global hit rate.

## Two opening moves

Run `python3 -B global_checker_double_rectangle.py`. The generator preserves
the 705 original rows, then considers all two-move B starts at the 49
A offsets absent from the exceptional list in Fto/Thin.lean. It keeps
one input per edge signature. The selected 1,689 rows account for
19,457,280 disjoint B blocks. Each has 933,120 rotation classes.

DoubleRectangle.lean checks ordered-pair injectivity for every opening
and uses Shell.sparse to charge at most 2 + 10 + 11 turns on new rows.
DoubleRectangleData.lean checks the input budgets and signature ordering
in the kernel, proves 18,155,977,113,600 rotation classes covered, and
counts 31,408,133,361,038,902,886,400 outside this region.
DoubleRectangleExtension.lean proves containment of the old region.
The difference of 10,577,549,721,600 applies only against the 705-row
construction. Other receipt sets may overlap. The exact residual predicate
is nonmembership as specified by Double.membershipArea.

The independent native matcher recovered all 1,689 planted inputs and
rejected 1,689 mutations. Setup took 0.088 seconds and the positive scan
0.038 seconds locally. Native indexing remains separate from the Lean proof.

## Two moves with a single omitted corner action

Run `python3 -B global_checker_trim_rectangle.py`. TrimRectangle proves
that at each of the 32 excluded offsets at most one corner action
occurs in Shell.tails. The six offsets 44, 50, 52, 68, 70 and 76
omit identity. The rest omit the action of A shift sequence
0 1 0 1 3 5 2 4 3. The omission concerns the total A corner
action, including the offset representative.

TrimUnion combines full and partial rows using strict edge signatures.
TrimRectangleData checks the concrete list, the exact mass, containment
of Double.area and the mass outside this set. The 690 additional rows
each supply 11,519 complete blocks, adding 7,416,540,403,200 rotation
classes relative to Double.area. Total coverage is 25,572,517,516,800
in 27,405,390 blocks. The complement has 31,408,133,353,622,362,483,200
rotation classes. Its membership rule is the negation of
Trim.membershipArea. This complement can contain positions solved by
other methods. No historical union is claimed.

The native Trimmed matcher applies the exclusion after recovering the
physical input. Of 4,758 planted decisions across all rows it rejected
690 and accepted 4,068 as expected. Native decoding remains separate
from the kernel proof.

## Three opening moves and two ten-turn finishes

NearBlock.size and NearBlock.sound apply to any legal arrival within
13 turns. The B finish covers 933,088 rotation classes in its block.
Reserve the 32 distinct offsets from Shell.tails with the corresponding
exceptional corner action. Distinctness follows from the edge row and
the absence of nonidentity goal rotations between B members. The holes
are omitted by this proof and may have other solutions.

NearRectangle.compile takes three-turn openings with injective ordered
marks and distinct offset signatures. Each gives 11,519 separate
arrivals by Trim.partialRow, omitting one A corner action even at safe
offsets. Each arrival supplies the patch above. The exact residual rule
for the selected proof is failure of both the previous Trim.area test
and every selected partialEntry with a matching non-hole B continuation.

Run `python3 -B global_checker_near_rectangle.py`. Native selection
returns 4,629 candidate rows outside the earlier 2,379 signatures from
104 distinct openings. The generated kernel control uses the first
512 rows in signature order. NearRectangleData checks 5,503,099,224,064
rotation classes. NearRectangleUnion.total verifies a disjoint merge
with Trim.area and 31,075,616,740,864 rotation classes within 23.
The remaining 4,117 rows are verified separately below. The original
monolithic checks were stopped to bound local work. No overlap with
unrelated inventories has been assessed.

## Complete three-turn extension

Run `python3 -B global_checker_near_chunks.py` after generating the
512-row control. NearChunks checks 11 lists of exact numerical edge
signatures against the physical model. NearExpanded merges the
verified labels with the preceding signatures, proves strict ordering
after the merge, and verifies the openings. NearExpandedUnion checks
full disjointness and the following totals, in rotation classes.

* All 4,629 three-turn rows supply 49,753,606,070,688.
* Including the earlier two-turn region gives 75,326,123,587,488.
* The complement has 31,408,133,303,868,756,412,512.

The kernel theorem remainingObligation reduces upper 23 to the complement.
The extra rows do not establish any global diameter bound on their own.

Run `python3 -B global_checker_near_membership.py` for native recognition
of the combined region. The three-turn decoder inverts the edge lift,
uses ordered colour pairs to recover the A permutation, and reconstructs
B by corner tags before full-state comparison. One included case and
one omission at each stage passed for all 4,629 rows. Setup took 0.75 s
and 13,887 decisions including case generation took 1.12 s locally.
This is a native cross-check, separate from the mathematical kernel proof.

## Reusing an edge signature

Run `python3 -B global_checker_pair_separation.py`. Six unordered site pairs
on the A centre palette are permuted by every B move and every goal
rotation. Weight each pair with colours i,j by 8^(i+j-72) and sum.
NearPair.held proves invariance. NearPair.stamped proves that the sum
after the A run depends only on the opening and A trits. Therefore
unequal sums distinguish entire rows even if their edges align.
Equality alone says nothing about overlap. NearPair.joint proves the
mass rule for distinct (edge signature, sum) keys. NearPairSample checks
12 rows with signature 10128450465 totalling 128,978,888,064 rotation
classes. This example contains one previous row, so do not add its
entire mass to the previous total.

The native selector keeps all 4,629 previous three-turn rows first and
adds 8,745 distinct keys, giving a conditional increment of
93,993,364,676,640 rotation classes. The full extended list is not
kernel-certified. Prior partial receipt overlap beyond the specified
construction is unknown.

All matchings on three copies each of colours 36,37,38,41 give just 47
unordered pair multisets. Native enumeration distinguishes all 47 by
the sum. Even with free choice of openings, one full rectangle per
joint key on this fixed side can cover at most 246,400 × 47 × 11,520 ×
933,120 = 124,488,300,625,920,000 rotation classes. This limits the
selector, not arbitrary unions of rows sharing the same key. Large
gains require keeping multiple rows within each key.

## Repeated pair codes

For two physical prefixes X,Y including the A offset representative,
require equal edge rows and equal B palette with injective ordered
marks. Write actions as pullbacks. Equal edges force the aligning
B run to have trivial frame and edge action. The ordered marks then
force the same A corner action on each side. NearConjugate.forced
proves the resulting common-run equation for equal offsets.
NearConjugate.exampleAligned checks the premises and a pair-code
collision for openings 3,4,7 and 3,7,4 at offset 30.

Absorb the chosen A trits into X and Y. Write g for the common residual
A action and h for the aligning B action, both fixing edges. On
corners X g h = Y g in labelled permutations because legal corner
colours distinguish the ordered tags. Consequently h must be
conjugate to inverse(X) Y on corners. On A centres, g acts trivially,
so h must carry the observed colours of X to Y. Enumerate every
pair-preserving colour match and retain actual B actions. If none
belong to the required conjugacy class the entire two rows are
disjoint. Positive matches may still concern omitted positions.

Run `python3 -B global_checker_conjugate_rows.py`. Starting with the
13,374 native rows, the test accepted 736 further rows, checking each
against all earlier rows at its key. All accepted additions have the
same offset as the original row. Conditional increment 7,910,705,134,592
rotation classes. The 192 rejected trials are not distance exclusions.
For three controls, scanning all 11,520 A actions and recovering B
from visible corner tags gave 0, 0, 72 full-action intersections before
any omissions, matching the class counts. Runtime about 2.3 seconds.
The class table, concrete exclusions and extended total are native
only. The prior kernel total is unchanged.

## Rows with repeated ordered marks

Let X be a labelled opening followed by a fixed A trit representative.
Write G for the 11,520 corner actions. For g in G, append the A action
with those corners and trivial edges. All arrivals have the same edge
row. Let H stabilize the B palette of X under these A actions, and K
stabilize the A palette under edge-fixing B actions, in the same corner
coordinates. Two arrivals g and f represent the same block exactly when

    f belongs to H g intersect g K.

Indeed equal edges force the frame and final edge action to be trivial.
The B palette requires f g⁻¹ in H. The corners force the final B action
to be g⁻¹ f, and the A palette requires this action in K. Conversely
these conditions match every site. The size of the equivalence class of
g is |g⁻¹ H g intersect K|. Summing the reciprocals counts distinct blocks.
Independent conjugations of H and K only reindex g by left and right
multiplication, so a 28-entry symmetric table suffices for the seven
observed subgroup types. Removing one exceptional A action loses a block
only when its class is a singleton.

Run `python3 -B global_checker_stabilizer_rows.py`. Native enumeration
of both 369,600-colouring sets gives 66 orbits per side and seven
stabilizer types. Of 136,604,160,000 palette pairs, 118,576,742,400
give 11,520 distinct blocks. The minimum is 3,936. This is a distribution
over colours at a fixed offset, not a union across openings.

Run `python3 -B global_checker_stabilizer_panel.py`. The first opening
with repeated marks for each new signature gives 7,391 rows outside
all previous 7,008 signatures. They retain 84,913,699 distinct blocks
after dropping the exceptional action. Selecting one witness per block
and omitting the 32 B exceptions gives 79,231,953,572,512 rotation classes
in this construction. The native run took 2.1 seconds including 21
controls comparing full visible sites after undoing labelled corners
by edge-fixing B actions. The controls cover every observed combination
of unordered subgroup-type pair and singleton status.

NormalizedBlock.exactKey proves equivalence with paired centre ranks
after common edge/corner alignment. NormalizedBlock.certify proves
the mass of an injectively keyed selection with certified arrivals.
The subgroup census, concrete selection and deep linkage to those Lean
hypotheses remain native. No general historical novelty is claimed.

## Opposite palette separation

NearReverse.backwards handles openings with repeated original marks.
For a fixed A trit offset, all possible A continuations have identical
edges and identical colours on the A ring sites. A B alignment between
two such continuations has trivial goal frame. If the ordered pairs
on those ring sites are distinct in the B coordinates, the B alignment
must fix every corner. The original A actions must then agree because
ordered corner sticker pairs distinguish every legal corner. This
is sufficient for disjointness even when the first palette repeats.

Run `python3 -B global_checker_reverse_rows.py` to regenerate
NearReverseData. The first-opening selector from the stabilizer
experiment has 1,073 reverse-injective signatures. Allowing another
representative for each signature yields 2,932. These are drawn from
the 7,391-signature native experiment and must not be added to it.

NearReverseData checks the selected 2,932 signatures and opposite
marks in 23 batches. NearReverseUnion.merged proves disjointness
from all 7,008 earlier signatures and certifies 106,839,965,237,792
rotation classes within 23, a gain of 31,513,841,650,304 over
NearRectangle.Expanded.resultAll. NearReverseUnion is the file name.
The theorem namespace is Fto.Lower.NearReverse. The previous native
matcher covers the original region only.

## Directed edge cycles and the exchanged copy

Run python3 -B global_checker_swap_stripes.py. The 9,940 entries are
read from the Lean data for Trim, NearRectangle, Expanded and NearReverse.
The rotation-class count of the original region is 106,839,965,237,792.

Apply the B turns 3,4,7,6 once each on edge sites. The permutation D
is four directed triangles and commutes on edges with all B turns and
free rotations. For an edge labelling x use the arcs (x(i),x(D(i))).
DirectedStripe.preserved and sameRow check the invariant in Lean.
This distinguishes orientations discarded by the earlier unordered
triple signature. Unequal keys suffice to separate regions.

Exchange checkerboards by GlobalCheckerSwap. The exchange preserves
cost, carries rotations to rotations and is its own inverse. Hence the
exchanged rows remain disjoint. Within each original A arrival the 81
final B edge offsets have 11,520 rotation classes apiece before omissions,
by BlockLadder.familyAll, familyInj and noRot. NearBlock omits exactly
one at each of the 32 listed offsets. For each exchanged offset keep it
only if its directed key misses the entire original key set. No claim is
made about the discarded offsets. Distinctness within the exchanged copy
follows from injectivity of exchange, independent of the new keys.

Of 805,140 row/offset pairs, 732,841 pass. There are 24 entire rows,
9,900 partial rows and 16 empty ones. Two native encodings agree on
every retained offset, computing successors after the exchange or
sorted directed triangles after conjugating the moves first. Local time
1.38 s. Charging the exact omissions gives 97,245,835,833,751 additional
rotation classes disjoint from this baseline, or 204,085,801,071,543
combined. The skipped 9,594,129,404,041 exchanged classes may overlap.
Even charging all 32 omissions to each nonempty partial row gives an
additional 97,245,704,505,632. The counts and their data linkage are
native, not a new Lean mass theorem. The gain is relative to this
baseline only. In the quotient including checkerboard exchange all
these images represent already covered orbits.

## Fresh directed stripes beyond the 9,940-row symmetry closure

The frozen results/global-fresh-stripes.tsv stores three native opening
moves, the A trit index, a forward-mark flag and an 81-bit B offset mask
(low bit is offset zero). Each selected row has either injective forward
marks or injective reverse marks. FreshStripes.covered proves solution
existence within 23 for all 206 parent regions. DirectedSlice.priced
proves the mass of each individual offset in rotation classes and its
23-turn guarantee. The price is 11519 times 11520, with the second
factor reduced by one on the 32 exceptional offsets.

The selector first saturates the old directed keys under the 24
side-preserving transformations modulo rotations. It chooses one
representative per new free stripe orbit. It rejects offsets whose
side exchange reaches an old key, or a selected orbit with lesser
or equal key. No completeness of this heuristic is required.

The independent native audit uses no directed keys. It pins edge label
zero to the first edge site by a unique rotation. It reconstructs all
805140 old rotation-normalized edge arrangements by playing each
opening and each B offset. For each of the 15298 retained slices it
applies all 576 paired actions to the exact edge permutation, checks
that all images are distinct, and checks all 48 pinned images against
the old set and each other across slices. The 734304 pinned images
are distinct and disjoint from the baseline. Thus every counted
rotation class in each slice belongs to a separate full symmetry class.
Their native sum is 2029956048440 full classes outside the old
construction, before checking other historical inventories. The
baseline of 106839965237792 is in rotation units and cannot be added
directly to this number. No formal union across the native manifest
or global novelty claim is made.

Reproduce from lower/h200 using a fresh output path for the selector.

    python3 -B global_checker_fresh_stripes.py /tmp/new-stripes.tsv
    cmp /tmp/new-stripes.tsv results/global-fresh-stripes.tsv
    python3 -B global_checker_fresh_audit.py lean | cmp - ../../lean/Fto/Lower/FreshStripes.lean
    c++ -O3 -std=c++17 global_checker_fresh_audit.cpp -o /tmp/check-stripes
    python3 -B global_checker_fresh_audit.py | /tmp/check-stripes

Keep C++ assertions enabled. Compile FreshStripes then DirectedSlice
with the project Lean toolchain. The TSV SHA256 is
44699ec3b1314179de15e2f8db26515f3cf5162a18ab3c0caf14898b7387f244.
