# Shared-opening piece certificates

## Predicate and cost

Let `f` be a solved frame, `x` a legal target, and `b = run(f,g)` for a
shared opening `g`. Take pinned bank words `e,c`. Require that `e` fixes
the corner sites at `b`, and `c` fixes the edge sites pointwise. The key
condition is that `run(b,e)` and `run(b,inverse(c))` agree on all 24
centre colours. Then `run(b,e c)` has the corners of `run(b,c)`, edges
of `run(b,e)`, and centres of `b`. If `run(x,g)` equals that mixed state,
the solution `g inverse(c) inverse(e) inverse(g)` costs
`2|g|+|e|+|c|`. A preliminary alignment `u` adds `|u|` and changes the
match to `run(x,u g)`. These are sufficient conditions with all moves
charged. `ParallelPieceLoops.lean` proves the physical merge and both
charged lifts in `Fto.Model`.

The native join uses the pinned edge and corner banks, keys on the
intermediate centre colours, and deduplicates the full visible corner
and edge state at the fixed solved centres. It checks the full 60-site
composition for every admitted product, and separately replays samples
in both models. For `|g| ≤ 2`, fixed frame and no preliminary alignment,
the result is 709,000 distinct states from 1,401,443 admitted products
with 692,443 duplicates. Requiring each loop to restore centres
independently gives 691,721 states, so joint restoration adds 17,279.
The fibre has 2,759,049,216,000 states under the previously audited
legal-product model. Its exact unrepresented complement for this
particular join is 2,759,048,507,000. This is not a global novelty count.

## Capacity veto for the entire pinned-bank architecture

Even allowing arbitrary `g` and either order of `e,c`, the number of
states this architecture can produce in that fixed fibre is at most
24,421,923,145, or 0.885158%. This generously ignores every guard and
all collisions. Normalize `g` using same-face reduction and commuting
opposite faces; this preserves the labelled action without increasing
length. If either bank word is nonempty, its pinned cost is at least 8,
so `|g| ≤ 7`. The empty pair gives solved once. For each depth `d`,
multiply the number of normalized openings by the number of nonempty
bank pairs with `2d+|e|+|c| ≤ 23`. Sum, double for the two orders, and
add solved once. The resulting complement lower bound is
2,734,627,292,855 states in the fixed fibre.

The same word-volume bound holds without fixing target centres. Even
granting all 12 solved frames, there are at most 293,063,077,740 outputs.
The audited legal-product population is
`11520 × 239500800 × 369600² = 376897600550338560000000`.
Thus this entire pinned-bank template reaches less than one trillionth
of the fixed-reference legal population, even before overlap. This
absolute bound does not assume the bank is closed under symmetry.

The exact native cost histograms and per-depth products are in
`results/global-checker-shared-conjugator-capacity.json`. The DP and
arithmetic are kernel-checked in `SharedConjugatorCapacity.lean`.
Connecting its cost histograms and move grammar to the physical banks
remains a native verification obligation. This veto applies to the
pinned words and shared-conjugator form only. Independently conjugated
loops, different banks and unrestricted solutions are outside its scope.
In particular it does not show any
state has distance 24.

Allowing an arbitrary charged preliminary alignment `u` as well gives
an upper bound of 79,309,577,024,147,497,824 outputs at budget 23
across all frames. This includes both loop orders and excludes the
empty/empty correction, which is an unrestricted scramble. The bound
still ignores guards and overlap. The budget is `|u|+2|g|+|e|+|c|`.

## Center-first alignment veto

For one independently chosen legal named center pair, the native 6+5
join finds 246 normalized half-pairs reaching any solved frame's center
colours, at combined lengths 9, 10, 11 in counts 6, 25, 215. These are
counts with multiplicity. All 246 paths are saved. Let `R(t)` bound
the number of possible fixed-centre endpoints reached from a solved
frame in at most `t` turns, summing over frames. Native inventories give
`R(11) ≤ 717393`, `R(12) ≤ 7850193`. For a fixed middle of one or two
moves, Cauchy–Schwarz bounds matching 6-turn halves by 7,653,609 per
frame. Length 13 adds at most `12·16·7653609`, and length 14 at most
`12·(16+256)·7653609` to the length-12 inventory. Rotation preserves
the normalized half-word counts by permuting opposite-face pairs and
sorting each commuting pair. Thus the union of all solutions that
first align these center colours within 11 turns has size at most
`6 R(14) + 25 R(13) + 215 R(12) = 188556749334`, or 6.834121%
of this fibre. At least 2,570,492,466,666 states lie outside this
restricted schedule. This is an upper bound using multiplicity, not
an exact covered union. It says nothing about solutions with no such
early center alignment. The arithmetic and generic word reversal are
kernel-checked; the inventories, grammar and fibre size remain native
inputs.

## Charged corner residual and guarded supply veto

The frozen corner table contains 11,357 within-23 corner-only witnesses.
After an alignment `u`, it applies when the rotated target has solved
edges and centres, and the table tail costs at most `23-|u|`. On the
same named center fibre and 174 distinct alignments above, this gives
86,062 distinct states from 86,250 products. Of these, 83,195 already
belong to the aligned shared-opening piece union at the charged budget.
The 2,867 additional states are novel only relative to that named union.
The full-state overlap test uses edges as a filter and corners as the
final key. The table is pinned by SHA-256 in the reproducer.

For these constructive routes, allow arbitrary `u` and `g`, both orders
of the pinned piece loops, all 12 frames, and the extended corner-only
tail. Count all products with nonempty corrections and ignore guard
failures and overlap. At budget 22 the union has at most
6,211,003,249,296,243,672 states. The relaxed monochrome guard has
135,408,950,980,862,017,536,000 physical states under the audited
product census. Even if every supplied state were a guard, these routes
could supply at most 0.004587% of it. A one-turn lift has at most 17
preimages per supplied state, hence reaches at most 0.028015% of the
whole legal population. This rules out a 10% global gain from this route
family, even under ideal overlap. It does not rule out other methods of
solving guard states. Empty/empty correction is excluded because it
reduces to an unrestricted scramble.

The general guard transfer and sharper incidence-based sufficient
thresholds are in `global-checker-guard-lift.md`. The arithmetic is
kernel-checked in `SharedConjugatorCapacity.lean`. Guard cardinal and
bank interpretation remain native premises.

## Removing the pinned corner table

The native 4+4 projection check finds 37,665 normalized halves. Equal
edge-and-centre projections always have equal corners, and all 69,905
literal halves are represented. Thus no nontrivial corner-only visible
correction has cost at most eight. Every ≤8 word splits into two such
halves; the argument applies to every solved frame by rotation.

Grant *all* 11,519 nonidentity corner configurations at cost nine. With
an arbitrary charged prefix at budget 22, the upper bound across frames
is `12·11519·sum(W[d], d=0..13) = 52,526,888,434,212,083,316`, where
`W[d]` counts normalized words. Adding the pinned shared-loop route gives
at most 58,661,505,513,981,817,428 states. Its one-turn lift covers at
most 0.264594% of the legal population. This broader bound also ignores
overlap. It does not constrain arbitrary edge corrections or unrestricted
solutions. The 4+4 check and word-to-physical identification are native.

`GuardTransfer.lean` proves the charged lift for any full-state guard.
For this particular monochrome guard, the native centre census gives
576 named centre pairs outside its two-turn neighbourhood. If every
legal full state in the guard has a ≤21 solution, every state outside
those 576 fibres has a ≤23 solution. The complement is at most
1,589,212,348,416,000 fixed-reference states. This is conditional on
full-state supply, including edges and corners. The separate symmetry
census groups the 576 centre pairs into eight orbits. It does not prove
that the guard itself is solved.

## Reproduction

From `lower/h200`, run `python3 -B global_checker_parallel_piece_join.py`,
`python3 -B global_checker_shared_conjugator_capacity.py`, and
`python3 -B global_checker_fixed_center_alignment.py --recount`.
The last command rebuilds the bounded 6+5 join and rewrites the saved
alignment paths. Run `python3 -B global_checker_corner_lift_capacity.py`
for the charged corner overlap. `global_checker_parallel_piece_loops.py --samples PATH`
reproduces the independently guarded control. Results carry bank hashes.
Run `python3 -B global_checker_corner_radius_veto.py` for the 4+4 check.
From `lean`, build `Fto.Lower.ParallelPieceLoops` and
`Fto.Lower.SharedConjugatorCapacity` and `Fto.Lower.GuardTransfer` with
Lake. No GPU is required.
