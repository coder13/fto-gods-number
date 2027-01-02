# Face-Turning Octahedron lower-bound verification

**Cailyn Sinclair · 31 December 2026 · Research draft**

The detailed paper is available in [LaTeX](FTO-LOWER-VERIFICATION.tex) and
[PDF](FTO-LOWER-VERIFICATION.pdf). It explains the metric,
batch equivalence, normalisation, symmetry and safe pruning, the audit,
Lean certificates, and the remaining proof obligations.

## Current result

No new global lower bound has been certified. The frozen audit verifies
16,565,760 supplied solution rows across 1,438 selected families. These are
positive words of length at most 23, not exact distances. The 1,438
selected families do not cover all legal states directly. The native symmetry
expansion has 100,452 distinct bodies and misses even a legal one-turn state.
See [the coverage probe](h200/coverage_probe.py) and its
[output](h200/results/selected-coverage-probe-v2.json).

A Lean certificate proves the 23-turn upper bound for every legal state
with the particular body of family 1161. A separate small example
certifies an exclusion through depth two. Neither result proves an
exclusion through depth 23.

Eight additional canonical bodies have independently replayed neighbour
ledgers. Their 4,608 distinct symmetry images add 4,423,680 positions
up to free rotations. The frozen collection and these bodies together
cover 100,857,600 positions up to rotations. See
[the neighbour audit](h200/results/neighbors-20261231/) and
[the census argument](h200/BODY_CENSUS.md). The census counts
31,408,133,379,194,880,000,000 legal positions up to rotations.
The conditional Lean product theorem describes the remaining global
coverage obligation. No universal 23-turn bound follows from these
selected families.

The neighbour scan also identifies partial coverage for 2,722 candidate
bodies. Seven were complete by transfer alone. A local CPU search supplied
the remaining row of an eighth body. Only complete, independently replayed ledgers count
toward the total above. No paid pods are needed to reproduce this work.

## The six-corner twist

All **15,196** full-state symmetry classes with stabiliser order
at least eight have a replayed solution through 23 in the computational
census. The last case was the position with all six corners twisted
in place and everything else solved.

[Lean checks](../lean/Fto/Examples/TwistCase.lean) the 20-turn word
`295ef4d1ad12d1c716ad` and proves the 23-turn bound for **every legal
state with solved edges and centres**. The [packed search](h200/twist_packed.py)
found four directed crossings at depth 20 and none through 19. The
[separate kernel certificate](../lean/Fto/Lower/TwistPacked10.lean)
excludes solutions through ten moves. The formal distance interval
is **11–20**. The evidence for optimality at 20 is computational.

## Order-six search

The pilot and [follow-up searches](h200/order_six_followup.py) have
**728 distinct verified classes out of 11,876** on order-six bodies.
[Lean checks all 728 words](../lean/Fto/Examples/OrderSix.lean) and
[extends the bound to their symmetry images](../lean/Fto/Lower/OrderSixOrbit.lean).
[Legality follows by reversing each solution](../lean/Fto/Lower/OrderSixLegal.lean)
from its reachable final frame. The counts of distinct images are computed separately.
There are 11,148 unresolved classes. The [general proof](../lean/Fto/Lower/TwoFronts.lean)
gives sufficient conditions for a negative certificate. For [case 1136](../lean/Fto/Lower/OrderSixBall.lean)
a more specific reduction needs eight transformations of each solved-ball
representative. The exact search through 20 found no word, but a longer
CPU attempt produced a **23-turn solution**, now checked in Lean.
This case cannot raise the lower bound.

[Cases 31 and 32](h200/six_supergroup.md) share a search graph with
52,600 canonical edge arrangements. The [first run](h200/results/six-shared-20.log)
and [two-layer check](h200/results/six-stream-20.log) found no solution
through **20 turns** for either case. The second version kept 21,527,543
rows in its search history, down from 276,469,868. Both searches share
the same graph and code. [Lean checks the shell argument](../lean/Fto/Lower/SharedShell.lean)
conditional on the graph, target maps and comparison results. Those
concrete checks remain computational.

The next run returned **22-turn solutions for both cases**. We stopped
after replaying the paths. [Lean verifies the two bounds and legality](../lean/Fto/Lower/SharedCases.lean).
We do not know whether 21 turns suffice for either case.

The [sampler](h200/six_sample.py) joins an 11-turn path with a 12-turn
path. It returned 18 more words. For case 34 the first 8,192 sampled
buckets missed. Retrying with eight symmetry images found a solution
in the first 1,024 buckets. A further 471 buckets gave a solution for case 33. The
[replay script](h200/six_witnesses.py) reconstructs the words from
[saved paths](h200/results/six-samples/), including the orientation
change. A miss cannot establish a lower bound.

The [smaller symmetry graphs](h200/six_half.md) supplied four more
23-turn solutions. The first 608 sampled buckets missed 1074 and 1079.
[Pruning repeated and commuting turns](h200/six_half_prune.md) let us
check more buckets. Both cases now have verified words.

A [mixed-centre search](h200/six_mixed_batch.md) shared comparisons
across 18 targets. It found five additional 23-turn solutions in 128
sampled buckets. [Independent replay](h200/six_mixed_witnesses.py)
compares all 60 sites at each meeting point and rechecks the solutions
in both models. Repeating the sample with turn ordering reduced probes
from 756 million to 359 million and returned the same five words.
Thirteen starts had no hit in that sample. Eight further words from smaller
graphs, 168 from [shared searches](h200/six_multi.md) and four from
[opposite-axis joins](h200/six_axis_engine.md) bring the total to 728.

## One search for 11,520 corner arrangements

For the common body of entries 30–35, a match on edges and centres
determines which starting corners the joined word solves. We recovered
1,918 of the 1,960 corner orbits from 512 sampled buckets. Reversing
solutions raised that to 1,944. Earlier words and short CPU searches
finished the family. The [saved paths and ledger](h200/results/six-body33/)
can be replayed with `python3 -B lower/h200/six_verify_body.py`.

[Two Lean proofs](../lean/Fto/Lower/Body33.lean) establish the same bound
for every legal state with these edges and centres. One checks 11,520 words.
The [compact proof](../lean/Fto/Lower/OrbitBatch.lean) checks 1,960 and
verifies that their symmetry images cover every corner row.

The [direct account](h200/results/direct-account.json) counts 100,961,280
positions from 1,448 complete families. Six of the 728 order-six cases
belong to the new family. The other 722 contribute 5,776 positions.
One order-two class adds 24. The [two partial batches](h200/six_generic.md)
supply 49,437 classes of size 48, adding 2,372,976 positions. The
total is **103,340,056** positions
modulo free rotations with verified solutions through 23. See the
[symmetry census](h200/results/symmetry-census.json) and
[reduction notes](h200/REDUCTIONS.md) for the scope of the computations.

## Growing the 23-turn boundary

[Lean proves](../lean/Fto/Lower/Extend23.lean) that an upper bound of 23
is equivalent to all direct neighbours of **every exact distance-23 state**
being solvable in at most 23 moves. A verified 23-turn solution suffices
to generate candidates. Its optimality is a separate question.
[All 64 extensions](../lean/Fto/Examples/Extend23.lean) of the first two
paths have checked solutions through 23. [Reproduction and scope](h200/EXTEND23.md)
explain how to import another ledger and prepare a candidate for exclusion.

The first path has all corners solved up to a whole-puzzle rotation.
This describes one of the 960 relative corner configurations. The
[short counterexample](../lean/Fto/Lower/CornerCriterion.lean) has
the same property and distance two. The possibility that a hardest
position has aligned corners remains open.

A separate [computational construction](h200/six_axis_volume.md) bounds
the size of the 23-turn ball from below by 10,021,778,012,440,981,319
positions modulo rotations. It also reaches at least one corner arrangement
for 60.56% of bodies. Its counts overlap the direct certificates.
Neither calculation closes the remaining families.

## Reproduce

From the repository root, with Python 3, Lean 4.37.1 and Lake available

```sh
bash lower/h200/verify_lower.sh
```

The script checks the frozen hashes, recomputes the paper statistics,
runs rejection tests, independently replays the positive evidence in
two models, and builds the Lean examples. The replay takes several
minutes. The frozen inputs, provenance and replay log are in
[the audit snapshot](h200/results/audits/20261231-1427/).
The sticker-model transfer imports the existing upper-bound development,
so a clean Lean build can take substantially longer.

To reproduce the census and replay the additional ledgers with a C++17 compiler

```sh
bash lower/h200/verify_census.sh
bash lower/h200/verify_extensions.sh
```

Set `FTO_DEEP=1` to repeat the larger twist and shared searches as well.
The generated `Fto.Examples.Neighbor*` modules certify each of the
eight fixed bodies. Their generators and ledger hashes are recorded
in the repository. The census arithmetic and symmetry expansion remain
Python checks.

To run just the positive replay

```sh
python3 -B lower/h200/audit_positive_catalogue.py \
  --pilot-archive lower/h200/results/pilot24/ledger-handoff.tar.gz \
  --completed lower/h200/results/audits/20261231-1427/completed.tsv
```

To rebuild the paper

```sh
tectonic --outdir output/pdf lower/FTO-LOWER-VERIFICATION.tex
```

The resulting filename is `FTO-LOWER-VERIFICATION.pdf`.

## If a candidate remains

`lower/h200/export_candidate.py` requires a complete target receipt
set, incorporates available positive words and exports a legal
candidate only as an **uncertified search lead**. The reference
`emit_lean_exclusion.py` generates an unfiltered kernel proof attempt.
Its depth-23 search is generally impractical. A scalable proof still
needs certified pruning or symmetry subtrees and a verified connection
to the data. A timeout or a missing GPU hit cannot establish a lower
bound.

See [the Lean proof guide](LEAN.md) for the conditional exclusion
theorems and [FTO-32](../upper/FTO-32.md) for the existing upper-bound
argument.
