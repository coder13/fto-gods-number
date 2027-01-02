# Pooled families in the global schedule

The frozen 110-family union is mapped into the same body-first target
namespace as the global scheduler. Each record gives the full edge-catalogue
index, centre-pair rank, canonical body, and number of distinct corner
targets. A target's corner rank is the lexicographic rank in the sorted
11,520-element corner orbit. For nonfree edges only the canonical slots
are occupied. Edge index here is the full catalogue index, not the compact
free or nonfree edge rank.

The audit reads every archived ledger and Lean source, checks their
hashes, replays every source and transported scramble in the native model,
and replays three evenly spaced ranks per family in the geometric model.
It also checks the aggregate Lean source hash against the separately
compiled union audit. The per-body binding digest commits to the source
corner rank, destination corner rank, symmetry index and transported
scramble, including repeated targets. Distinct body minima prove that
the listed target sets do not intersect each other.

The 1,267,200 source rows reduce to 1,181,482 distinct full symmetry
classes, comprising 656,640 free-edge and 524,842 nonfree-edge targets.
The raw framed mass is 680,140,800. These counts are for this union only.
Other partial inventories may overlap. The audit does not establish
global coverage or rerun Lean compilation.

```sh
python3 -B lower/h200/global_checker_pooled_schedule.py \
  /private/tmp/fto-free-edges.tsv /tmp/pooled-schedule110.json
python3 -B lower/h200/global_checker_pooled_schedule.py \
  /private/tmp/fto-free-edges.tsv \
  lower/h200/results/global-checker-pooled-schedule110.json --check
```

The edge catalogue must match the pinned digest in
`global_checker_target_schedule.py`. It can be rebuilt with that script's
`--build` option. The frozen report was generated on the local CPU.

## Streaming target receipts

The exporter creates one replayable scramble per distinct canonical target.
Columns are full edge-catalogue rank, centre-pair rank, corner rank,
solving scramble, source family, source corner rank, and symmetry index.
Rows are grouped by source family and sorted by corner within that family.
The full edge rank must be translated to the appropriate compact free or
nonfree edge rank before insertion into those respective address spaces.

```sh
python3 -B lower/h200/global_checker_pooled_export.py \
  lower/h200/results/global-checker-pooled-schedule110.json /tmp/pooled110.tsv.gz
python3 -B lower/h200/global_checker_pooled_export.py \
  lower/h200/results/global-checker-pooled-schedule110.json /tmp/pooled110.tsv.gz \
  --audit-edges /private/tmp/fto-free-edges.tsv
```

The independent export audit decodes every address, checks canonicality,
replays every scramble, and reconciles orbit mass per body. Its digest
is recorded in `results/global-checker-pooled-export110-audit.json`.
The 20 MB compressed export is reproducible and is not checked in.

## Complete-inventory overlap

`global_checker_pooled_overlap.py` normalizes bodies under all paired
symmetries before comparing against the named ring, gaps, inverse,
refresh, return, seams and local-bundle inventories. It found no overlap
with their 3,324 distinct body orbits. Thus the 110 pooled bodies add
1,181,482 full classes relative to those inventories. The report does not
deduplicate against partial-state inventories.

```sh
python3 -B lower/h200/global_checker_pooled_overlap.py \
  lower/h200/results/global-checker-pooled-schedule110.json \
  lower/h200/results/global-checker-pooled-overlap110.json --check
```

## Earlier partial witnesses

The named seven sparse inventories in
`global-checker-pooled-partial110.json` have no intersection with the pooled
body union. This is a scoped result, not a complete historical deduplication.

For 60 pooled families with archived pre-direct transfer files, a separate
native replay finds 674,746 distinct targets supplied by transfers and 692
additional targets supplied by prefill. The remaining 426 targets required
the later completion files. Fourteen of those families had no remaining
canonical targets before direct solving. The other 50 families lack the same
pre-direct file format and are excluded from this calculation.

These are per-family availability counts. Transfers can depend on other
pooled families, so they cannot be subtracted from global coverage as a
chronological union. The recorded report is
`results/global-checker-pooled-predirect110.json`.

```sh
python3 -B lower/h200/global_checker_pooled_partial_overlap.py \
  lower/h200/results/global-checker-pooled-schedule110.json \
  lower/h200/results/global-checker-pooled-partial110.json --check
python3 -B lower/h200/global_checker_pooled_preexisting.py \
  lower/h200/results/global-checker-pooled-schedule110.json \
  lower/h200/results/global-checker-pooled-predirect110.json --check
```

## Stage 114 and commuting-prefix transfer

The 114-family pooled schedule contains 1,227,562 canonical targets,
including 702,720 free-edge and 524,842 nonfree-edge targets. Relative to
the 3,324 named complete-body inventory, no body overlaps. The seven named
sparse inventories likewise have no matching targets. These comparisons
do not cover all historical partial witnesses.

For the 64 families with archived pre-direct inputs, transfers and prefill
supply 721,425 of 721,944 canonical targets. The remaining 519 were supplied
by later completion files. The order of dependencies prevents interpreting
this as a globally new coverage count.

`Fto.Lower.NeighborPrefix` proves soundness and the length bound for
transferring a scramble across a turn using spare budget or commuting a
prefix until cancellation or combination. The native comparison checks
69,904 short cases and 1,056 archived transfers. This theorem does not
assert that a suitable transfer exists for every target.

A retrospective alternate-source test found 50 one-turn routes among the
certified pooled families into the 64 pre-direct families. They supply 221
of the 519 missing targets, leaving 298. The audit independently replays
each transported scramble in both models and checks its source and both
symmetry actions. These sources may have been completed after the target's
original direct solve, so this is a potential scheduling improvement, not
an additional chronological or global coverage count.

```sh
python3 -B lower/h200/global_checker_pooled_alternate.py \
  lower/h200/results/global-checker-pooled-schedule114.json \
  lower/h200/results/global-checker-pooled-alternate114.json --audit
```

An acyclic variant uses only pre-direct witnesses for the 64 families
with archived inputs. The other 50 families are assumed fully available.
In one round this supplies 166 additional targets, leaving 353. No new
targets appeared in the next round with the chosen shortest available
scramble per canonical source. Both models replay the 166 transfers, and
the audit checks their round-by-round provenance. This is conditional on
the assumed 50 complete sources and the chosen transfer policy.

```sh
python3 -B lower/h200/global_checker_pooled_closure.py \
  lower/h200/results/global-checker-pooled-schedule114.json \
  lower/h200/results/global-checker-pooled-closure114.json --audit
```

## Stage 130

The independently replayed export contains 1,411,882 canonical targets:
806,400 free and 605,482 nonfree. No bodies overlap the 3,324 named complete
inventory, and no targets overlap the seven named sparse inventories.
The 80 families with archived pre-direct inputs have 905,624 of 906,264
targets available before direct solving. Assuming the other 50 families
are complete, the acyclic transfer policy supplies 202 of the 640 gaps,
leaving 438. The source witnesses and transfer dependencies were independently
replayed. All these counts retain the stage-114 scope limitations.

`Fto.Lower.PooledTrace` proves the length and goal properties of arbitrary
acyclic traces using explicit seed scrambles, prefix transfers, and symmetry
generators. Its seed-soundness premise is explicit. It does not establish
coverage of every legal state.

The ordered `Fto.Lower.PooledCertificate` interpreter checks explicit
seeds against all 12 goal frames, transfers through the verified rerouter,
and applies symmetry generators. Parent indices refer only to previously
accepted rows. Its `checked_within` theorem gives a 23-turn witness for
every accepted row. The interpreter has been kernel checked with a solved
state control. The stage-130 dependency audit remains a native audit;
its files have not been converted into a complete Lean interpreter input.

The 202 stage-130 acyclic transfers also have concrete kernel-checked
proofs in `Fto.Lower.PooledConcrete130`. Each proof checks the source
scramble, applies the proved transfer, transports through the symmetry
generators, and checks the final state equality. These prove individual
bounds; the source check does not require trusting the Python seed ledger.
The audit records the source hash and the allowed axiom set. This still
does not certify unlisted targets.

```sh
python3 -B lower/h200/global_checker_pooled_concrete.py \
  lower/h200/results/global-checker-pooled-schedule130.json \
  lower/h200/results/global-checker-pooled-closure130.json NEW.lean
(cd lean && lake build Fto.Lower.PooledConcrete130)
```

## Stage-130 two-turn transfer

The frozen body graph has 122 directed one-turn pairs and 1,274 directed
two-turn pairs with different consecutive faces. Of the latter, 1,252 pairs
are absent from the one-turn graph. The 1,734 enumerated two-turn routes
do not by themselves certify any scramble.

Applying two sequential prefix transfers to the 438 remaining gaps
supplied 144, leaving 294 under the same assumptions as the one-turn
closure. The 144 individual bounds are kernel checked in
`Fto.Lower.PooledConcreteTwo130`, including source scrambles, both transfers
and final symmetry alignment. The graph and scheduling counts remain
native computations. The concrete proofs use only the standard axioms.
Further transfer depths have not been measured for stage 130.

The indexed depth-four, six-turn-prefix-rewrite experiment supplies 161
of the 438 initial gaps, leaving 277. It includes the 144 two-turn targets
and 17 additional targets. The native dual-model audit checked all 161;
`PooledDirect130` kernel-checks the 17 additional target scrambles.
The initial seed assumptions still apply. A stale local seed cache was
rejected after the shared cache implementation changed, so the successful
audit rebuilt the seeds from the archived inputs.

Depth five with the same prefix rewrite found the identical 161 targets
on this frozen stage-130 schedule. All 161 passed the independent dual
replay audit. This is a stopping signal for the tested transfer policy,
not an impossibility result for longer or different routes.
