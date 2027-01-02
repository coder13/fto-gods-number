# Priced atlas transfer: whole-slice gate

The fixed frame-zero six-run diagonal atlas has 118,001,676 endpoints at
budget 23 and 70,903 at budget 17. Its minimum recorded price is 8, with a
dual-replayed eight-turn witness in the source JSON. These are minima within
the recorded prefix/final-core language, not unrestricted distances.

## Selected positive union

A center-normalizing word (a) permutes the solved center color blocks.
On visible states it induces a left action (T_a). On edges it permutes
labels by (a), on centers it relabels each color by its image under (a),
and on corners it decodes the unique corner action (g) and uses (ag).
The corner action is a permutation on the 11,520 visible corner states.
These maps commute with right moves, so if (x) has a word (w) from solved,
(T_a(x)) has the word (aw). A paired symmetry after this operation
conjugates the moves and sends the goal to a goal frame. Charge both words.

A 3+3 meeting of center partitions exhausts nonidentity actions with a
center-normalizing word of length at most 6. There are 120, all of cost 6.
They reach 78 literal named edge buckets in slice 12. Retain one action per
bucket, discard the bucket already used by the earlier six-transfer ledger,
and check the trit-transfer buckets are disjoint. The 77 new buckets give
5,459,531 distinct endpoints at cost at most 23, since each is an injective
image of the 70,903 source endpoints at cost at most 17. The previous selected
slice-12 union has 178,490,383 endpoints. The combined selected union has
183,949,914, leaving 1,019,744,590,049,650,086 of the
1,019,744,590,233,600,000 states outside this ledger. This is not a count of
all solved states or historical novelty. All 312 sample transfers were
dual-replayed, with 4,992 commutation controls. The native source masks and
index interpretation remain computational evidence.

## Whole-slice veto

A 4+4 center-partition meeting finds all 1,260 nonidentity normalizer actions
through cost 8, split 120/72/1,068 at costs 6/7/8. Even allowing any additive
right suffix after the source or after one such left action fails the slice
gate. No enumeration of full endpoints or suffix words is required.

Let (n_d) count source endpoints with recorded price at most (d). The native
histogram through 17 is 8:1, 12:150, 13:375, 14:2,535, 15:8,129,
16:23,095, 17:36,618. For higher budgets use the looser (n_{23}).
Let (F_{t,j}(y)) count locally trace-normal words of length (j) that
carry palette (y) on side (t) into a preimage of a chosen named slice.
The 576 paired actions split into 288 preserving and 288 swapping the sides.
For each named slice its 288 preimages on either side are distinct, so a
physical state has at most one matching paired action per side. The source
has a fixed side-0 palette; side 1 is bounded by its most favorable palette.

The projection DP starts with those preimages and runs inverse moves,
prepending each move only when its adjacent pair is allowed. A shortest
face-first spelling has no adjacent same-face turns and no inverted
commuting pair. Same-face products shorten, and swapping a commuting
inversion decreases shortlex. The grammar therefore contains a representative
of every suffix action of no greater cost. For the unmodified source the
upper bound for a slice is
[
 \sum_{j=0}^{15} n_{23-j}
 \left(F_{0,j}(y_0)+\max_y F_{1,j}(y)\right).
]
For a uniform bound replace the first term by its maximum too. The cost-8
source minimum limits the suffix to 15. With one normalizer of cost (l),
replace (n_{23-j}) by (n_{23-l-j}), stop at (j=15-l), and multiply
by the number of actions at cost (l). Sum these bounds and the identity
case. Overlap is counted generously throughout.

For right suffix alone, the largest source-specific upper bound over the
24 slices is 111,189,953,590,242 (slice 7). With one normalizer it becomes
111,205,826,593,770, or 0.0109053% of one slice. The uniform bound for any
source with no greater cumulative price profile is 121,858,060,502,616
(0.0119499%) per slice. Thus even with disjoint coverage, at least 4,185
such atlases would be necessary for half of a slice, and 8,369 for a full
slice. These are necessary counts, not a construction of that many atlases.

The bound concerns this recorded source, additive pricing and the stated
normalizer class. It does not rule out other source profiles, multiple
normalizers, seam discounts, other goal-frame source atlases or unrestricted
routes. It is a capacity obstruction, not a distance lower bound. The
source census, group model and projection DP are native computations, not
a Lean proof of global coverage.

## All twelve recorded goal frames

The same source gate was repriced with the eleven additional recorded frame
atlases. Their normalized recipe improvements are merged before the
minimum-price union. The 23-budget count is 130,045,874, matching the prior
all-frame ledger. The count through 17 is 72,275, with minimum 8. The
palette DP is unchanged because the fixed edge and side palette are unchanged.

For arbitrary additive right suffixes, the largest of the 24 slice bounds
is 111,369,500,573,982 (slice 7). Adding the short normalizers to the
**frame-zero source only** raises this to 111,385,373,577,510, or
0.0109229% of a slice. A uniform profile bound, taking both input palette
maxima, is 122,206,439,748,424 per slice. Even assuming disjoint coverage,
at least 4,173 such equally priced compound atlases would be necessary
for half a slice and 8,345 for a full slice. No such collection is known.
Normalizers were not applied to the other goal frames.

## Reproduction

Run from this directory in order.

```sh
python3 global_checker_normalizer_source.py --execute
python3 global_checker_normalizer.py
python3 global_checker_normalizer_capacity.py
python3 global_checker_right_atlas_capacity.py
python3 global_checker_right_atlas_projection.py --all
python3 global_checker_right_atlas_projection.py
python3 global_checker_right_atlas_projection_audit.py
python3 global_checker_mixed_atlas_capacity.py
python3 global_checker_all_frames_atlas_source.py --execute
python3 global_checker_all_frames_gate.py
```

The source census took about 7 s, the selected transfer audit 4.5 s, and
the 24-slice projection audit 14 s on the local CPU. The twelve-frame
source census took about 17 s. The projection DP
uses 369,600 balanced palettes per side, bounded to 15 steps. The separate
direct enumeration agrees through depth 3 on both sides. Runtime fields
vary on reproduction. No GPU or external work was used.
