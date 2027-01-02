# Reusing solutions across FTO families

This is a research checkpoint. All distances below are upper bounds for
particular positions. A failed search has no evidentiary weight.

## Closing small gaps

An edge and centre assignment fixes a family. It has 11,520 legal
corner assignments. Symmetries preserving the family can identify
several corner assignments. One solution for a representative then
supplies solutions for the entire orbit by renaming the turns.

The [baseline](results/global-inverse-counts.txt) included 1,663 complete
families. Among the incomplete families, 638 lacked at most 128 corner
orbits each. We chose all 85 lacking at most eight each. This left 509
corner assignments in 389 distinct orbits. We recovered a legal
24-turn [scramble for each](results/global-gaps-targets.tsv) from the
earlier ledgers. The first column describes the canonical state, which
can differ from the scramble's endpoint by a change of solved frame.

The [325 solutions](results/global-gaps-answers.tsv) from capped CPU
searches have lengths 18 through 23, with counts 1, 4, 13, 51, 88 and
168 respectively. Reusing these solutions gave [six more](results/global-gaps-derived.tsv),
four of length 22 and two of length 23. The independent union excludes
these six from its inputs and rediscovers them by propagation. The
[58 remaining scrambles](results/global-gaps-scrambles.tsv) at this
checkpoint belong to 31 families. Family numbers in that file are local
to the list. The [machine format](results/global-gaps-pending.tsv)
contains ID, actual endpoint and scramble in native turn order.

For each of the 54 newly complete families, we reconstructed all
11,520 solutions, checked them on 60 sites and 72 stickers, and ran
the Lean kernel on a generated proof using [GlobalFamily.lean](../../lean/Fto/Lower/GlobalFamily.lean).
Each theorem quantifies over all legal starts sharing that body's edge
and centre assignment. The [proof manifest](results/global-gaps-proofs.jsonl)
identifies the inputs and generated sources by SHA-256. The global
counting and deduplication program remains native code.

The [joint audit](results/global-gaps-counts.txt) found 1,717 complete
families and 8,411,558,900 positions covered modulo rotations. This is
an increase of 133,040 positions after overlap. The 622,080 rows checked
in Lean include many positions already covered in the baseline.

## Propagating two spare moves

The [next pass](global_ring.cpp) starts from the same 16,738,317
supplied solutions. The first neighbour pass can shorten a solution
through cancellation. Keep a separate flag whenever the resulting
solution uses at most 21 turns. Every adjacent position then has a
solution within 22 by undoing one turn. Repeating from the combined
22-turn set gives a 23-turn bound. Each pass reads a different flag
than it writes, so a result cannot propagate beyond its move budget.

The [new union](results/global-ring-counts.txt) covers 38,420,543,740
positions modulo rotations, up by 30,008,984,840. It closes seven more
families, all [checked in Lean](results/global-ring-proofs.jsonl).
There are 1,724 complete families in the native audit, leaving
56,800,010,473,822,132 incomplete. The earlier 58 now have 42 unresolved
representatives in 24 families. Two other families have newly entered
the range of one through eight missing orbits. The [baseline counts](results/global-workload.json)
use this later checkpoint. The earlier lists remain for reproduction.

## Replacing prefixes across families

The [prefix replacement counts](results/global-splice-counts.json) include 1,732
complete families and 38,420,745,324 positions modulo rotations. The
increase is 8 whole families and 201,584 positions after overlap.
The 577 families missing one to 128 corner orbits were the only targets
of this pass. Of their 33,227 missing orbits, 4,283 now have verified
solutions. This sample was chosen for closeness to completion.

Take an archived solution and cut off its first few turns. The suffix
still solves the intermediate position. To reuse it, follow a short
prefix from a missing start. A match requires the edges, centres and
corners to agree under the **same** symmetry and the two lengths to
sum to at most 23. The [search](global_splice.cpp) also uses inverse
scrambles generated from the actual archived turns. Centre colours
alone cannot reconstruct the inverse.

A prefix acts on the body independently of the starting corners.
Index the prefix with its family and symmetry. For every matching
suffix, undo the symmetry and prefix on the incoming corner row. This
gives exactly one row to test in the original family. At radius three
the index shrank from 96,790,251 records to 1,680,801. On Bespin the
two forward implementations found the same 1,427 starts with identical
solution lengths. They selected different equal-length solutions on
189 starts. Each run took about half a minute on one CPU core. The
reduction primarily saves memory.

| Input | Maximum new prefix | Maximum turns removed | Additional orbits |
| --- | ---: | ---: | ---: |
| Forward | 3 | 3 | 1,427 |
| Forward | 4 | 4 | 277 |
| Inverse | 3 | 3 | 1,062 |
| Reuse the first three outputs in both directions | 3 | 3 | 1,007 |
| Inverse | 4 | 4 | 33 |
| Reuse the preceding two outputs in both directions | 3 | 5 | 477 |

Each row counts only first discoveries in this order. A reuse pass
queues any new or strictly shorter solution. Each start has finitely
many possible improvements. It can discard alternate solutions, so a
miss does not exclude a short solution. The two reuse passes together
took about seven seconds. The radius-four inverse pass took about 130
seconds. Future searches should try reuse before extending the radius.

The [general Lean argument](../../lean/Fto/Lower/GlobalSplice.lean)
proves the lookup rule and explains why only the intersection of two
residual sets can remain open. The [audit](global_splice_audit.py)
replays the [4,283 solutions · local file](../../docs/research/local-data.tsv#L606) on 60
sites and 72 stickers, then generates a packed Lean kernel check. It
also rebuilds all 92,160 rows of the eight complete families for
[separate Lean proofs](results/global-splice-proofs.jsonl). The
representatives were absent from the previous coverage ledger. Their
orbit sizes give 4,126 × 48 + 138 × 24 + 9 × 16 + 10 × 8 positions.
The global enumeration and disjointness accounting remain native.
Of the earlier 42 tracked 24-turn scrambles, [34 remain open](results/global-splice-pending.tsv).
The [other eight](results/global-splice-shortened.tsv) have verified
solutions, three of length 22 and five of length 23. Seven of the
eight original scrambles contain consecutive turns of the same face,
so those could also have been shortened by a simple local check.
There is no optimality claim for any of them.

## Combined coverage and a 21-turn family

The [updated census](results/global-refresh-report.json) combines the
previous two passes, the independent 20-family search and cancellations
inside the archived solutions. It contains **1,752 complete families**
and **43,194,092,804 positions** modulo rotations. Of those positions,
4,773,347,480 were absent after prefix replacement. The census counts
the union, including overlaps between old partial families, new complete
families, inverse scrambles and propagated solutions.

The [refresh](global_refresh.cpp) combines turns of the same face even
when a turn of its opposite face separates them. This shortens 378,832
of the original 16,680,960 solutions by a total of 390,490 turns.
Keep the original solutions as well, since a different opening can
cancel a neighbour's turn. The 20 new family ledgers are reconstructed
from the other search's graph and checked against its proof digests.
The [combined list](results/global-refresh-completed.tsv) matches exactly
the 1,724 previous complete bodies, eight from replacement, and those
20. The [new gaps](results/global-refresh-gaps.tsv) include 657 bodies
with one to 128 missing corner orbits each. This list can grow when
families cross into the range from below 99% coverage. The original
34 pending scrambles remain open.

For one body, all 11,520 corner assignments now have solutions in at
most 21 turns. We obtained a second ledger for the same anchor found
by the family search. The [packed certificate · local file](../../docs/research/local-data.tsv#L446)
replays in the 60-site and 72-sticker models. The [Lean theorem](../../lean/Fto/Lower/GlobalRadius.lean)
uses the checked corner table to cover all legal starts whose bodies
can reach any symmetry image of that anchor within two turns.

| Maximum prefix | Cumulative families | Cumulative positions modulo rotations |
| ---: | ---: | ---: |
| 0 | 1 | 46,080 |
| 1 | 3 | 783,360 |
| 2 | 23 | 10,368,000 |

These 23 families already occur in the combined census. The Lean check
establishes the distance guarantee. Native code identifies the families,
checks the graph against the independent search and counts the positions.

For this particular anchor the [body walk](global_radius.cpp) has
[247 families within three turns](results/global-refresh-radius.tsv).
Of these, 224 are currently incomplete. To certify them all by this
route we would need a uniform bound of 20. The anchor ledger lacks
20-turn solutions for 1,947 corner assignments. Its stabilizer reduces
those to **191 distinct requests**. The second anchor ledger has the
same length profile and gives no additional 20-turn answers in that set.
Reusing solution suffixes from both ledgers gave a [20-turn solution](results/global-refresh-hit20.tsv)
for corner index 444, verified by `shorter444` and the two physical
models. This leaves **190 requests** from the [initial list](results/global-refresh-anchor20.tsv).
The shorter answer changes the budget for an already covered row.
The target families may have alternative routes even if this stronger
anchor bound fails.

### How far can full families take us?

For a uniform anchor budget of 23 − r, one body class covers at most
48 × 11,520 × P(r) positions modulo rotations. P(r) counts normalized
prefixes through length r. Each of the 48 possible images has at most
11,520 corners. Reversing a chosen prefix gives at most one start per
endpoint. The estimate gives full credit to every image and assumes
no overlap. Even then dividing the remaining population by this cap
gives the following lower limits on a search using only such anchors.

| Required uniform bound | Maximum prefix | Minimum number of anchors |
| ---: | ---: | ---: |
| 21 | 2 | 252,444,487,679,653 |
| 19 | 4 | 1,508,031,587,095 |
| 17 | 6 | 9,022,564,147 |
| 16 | 7 | 697,897,729 |

Getting below a billion anchors by this method alone would require
the equivalent of a seven-turn prefix. No 16-turn full family has
been established here. Sparse residuals and shared partial tables can
use different budgets on different corners, outside this estimate.

## One A40-month

Use 720 aggregate GPU-hours as a planning ceiling. Six A40s for five
days consume the same allocation as one for 30 days. The
[timing sample](results/global-a40-time.json) includes 1,276 distinct
audited families on six workers. Search time runs from the start of a
family through its last progress record. It excludes initial setup and
subsequent independent verification. Median time was 110.004 seconds,
mean 130.495 and 90th percentile 233.799. That gives 19,862 similar
families in 720 hours before overhead. The sample was selected for
symmetry and early stopping. Its median number of openings used was 81
and the median number available was 4,347.

A million independent jobs would have to average 2.592 seconds each.
A billion would have 2.592 milliseconds each. Even after [pairing
inverse directions](GLOBAL_INVERSE.md) and [sharing centre templates](GLOBAL_PALETTE.md),
there are 49,963,930,438,166 template inputs before prior coverage.
The [face-class refinement](GLOBAL_PAIR_TYPES.md) reduces that number
to 49,706,853,773,504, allowing 52.1 nanoseconds per template. Regrouping the same
work into larger batches cannot by itself meet this budget. The
[CPU interleaving tests](global_speed_notes.md) measure a different,
shallower search.

The [budget calculation](results/global-budget.json) also counts possible
restricted searches. For threshold h, a position must be fixed by at least
h actions in the full symmetry group. Family counts include only families
with at least one unresolved qualifying orbit. These rows overlap.

| Minimum h | Remaining families | Remaining state orbits | Seconds per orbit in 720 h |
| ---: | ---: | ---: | ---: |
| 8 | 0 | 0 | — |
| 6 | 2,104 | 10,882 | 238.19 |
| 4 | 210,353 | 3,148,563 | 0.823 |
| 3 | 2,098,680 | 37,147,098 | 0.0698 |

These are break-even targets. There is no proof that a hardest position
must have high symmetry. A 23-move upper bound would require full coverage.

## Reproduction

Run `bash lower/h200/verify_global_refresh.sh` from the repository root
for the independent 21-turn check. It generates `Anchor.lean` and checks
both the anchor and radius-two theorems. To reproduce the combined
census, pass the baseline `DIRECTORY/ring` after verifying the prefix
replacements. The full audit uses the family search's
`family_wave_reach.cpp`, its headers and the `results/family-wave/reach-*`
files. Its peak memory on Bespin was about 11 GiB.

To verify the prefix replacements after the baseline run below, use
`bash lower/h200/verify_global_splice.sh DIRECTORY/ring`. Add
`--search` to recompute all six search passes and compare their
digests. The default uses the saved solutions and regenerates the
Lean proofs. The verifier prints its working directory and writes
the remaining canonical starts to `rebuilt/remaining.txt`.

From the repository root with the Lean toolchain and C++17 installed,
run `JOBS=4 bash lower/h200/verify_global_gaps.sh`. The script prints
the temporary directory containing its reconstructed ledgers. To inspect
a generated theorem, run `python3 -B lower/h200/global_family_verify.py
DIRECTORY/rebuilt --emit BODY_HEX` with a body from the first proof manifest.
Use `DIRECTORY/ring` for the final seven families.
The search timings can be recomputed using `python3 -B
lower/h200/global_a40_time.py OUTPUTS` with the original private
`search.log` and `audit.log` snapshot pairs under `runpod-next`,
`runpod-parallel1` and `runpod-six/worker3` through `worker6`.
The verification script uses the archived timing summary and has no
dependency on private logs or a GPU.
