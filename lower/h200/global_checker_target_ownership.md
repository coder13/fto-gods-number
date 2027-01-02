# Target-owned checkerboard coverage pilot

This is a finite ownership and union experiment, not a diameter proof.
The target key is the lexicographically least full coloured state under the
576 paired move symmetries, ordered by edge and both centre palettes first,
then corners. The symmetry is retained when transporting solving scrambles.
The body is the 36-byte edge/centre suffix. The corner index is its position
in the sorted 11,520-element corner orbit. Together they recover the entire
canonical target. A body belongs to one of 32 shards by the first 64 bits of
SHA256 of the versioned body key. Hash collisions only co-locate bodies.

For a given target, the least source ID owns it and the least
(length, scramble, source ID) provides evidence. These choices are
independent. A witness from a nonowner can establish coverage. Missing
evidence stays unknown. TargetOwnership.lean proves associativity,
commutativity and idempotence of the abstract merge and that a retained
witness comes from an input. The Python implementation additionally replays
scrambles against the native and 72-sticker models. The full parser, group
computations, symmetry transport and concrete ledgers are computational
checks here, not Lean proofs.

## Frozen control

The eight blocks are deliberately overlapping finite subsets of the
checkerboard orbits of two frozen packed receipts. Some evidence is withheld
to exercise unknown and nonowner cases. There are 1,224 occurrences, 1,180
distinct keys, 42 repeated keys and 44 duplicate occurrences. There are
732 proven targets by replay and 448 unknown targets. Two best witnesses
come from nonowners. Repeated input adds zero and reverse order agrees.

The second program samples 32 distinct uniformly selected free-edge orbits
and 256 distinct uniformly selected balanced centre-pair ranks per edge.
It represents all 11,520 corners per body using bit masks. It also samples
32 producer-occupied edges separately. These are different sampling
strata. The free-edge stabilizer check ensures each body and corner is
already canonical. The native stabilizer chain checks the independent
corner/edge projection and the alternating-group kernel on each centre
palette. This establishes legality computationally using transitivity on
balanced colourings. A nonfree-edge control has stabilizer 48 and is handled
by full canonicalization.

Each 94,371,840-target panel had zero hits against this small fixture.
The separately selected known-touched controls contain 32 keys, 17 proven.
The union audit replays every source witness and checks forward, reverse
and repeated-list merges against the independently reduced ledger. The
zero-hit samples give no global novelty or throughput estimate. The fixture
is far too small to represent the full historical producer pipeline.
A production estimate needs actual producer inputs and historical overlap.

## Reproduction

Run from the repository root with a new output directory.

```sh
D=lower/h200/results/global-checker-target-ownership-v1
python3 -B lower/h200/global_checker_target_ownership.py "$D/input.tar.gz" /private/tmp/ownership-replay
python3 -B lower/h200/global_checker_target_shards.py /private/tmp/ownership-replay/ownership.tsv.gz /private/tmp/shards-replay --lists /private/tmp/ownership-replay/source-lists.tsv.gz
```

The ownership ledger columns are shard, body hex, corner index, owner,
status, witness source and solving scramble hex (or a dash). Source lists
contain source ID, body hex, corner index and scramble. Each panel manifest
contains edge index, centre-pair rank (A rank times 369,600 plus B rank),
and body hex. The binary masks concatenate 1,440 bytes per manifest row,
with bit i%8 of byte i//8 denoting corner i. The seen and proven masks are
separate. Reports record uncompressed hashes and sampling seeds. Timing is
machine-dependent and the ownership report's internal timer excludes final
export. The shard timer includes preparation, masks and union replay, and
excludes process startup and writing its final JSON report.

## Nonfree bodies and complete scheduling

For a canonical body b, compute its stabilizer S in the 576 paired
symmetries by comparing all 36 body bytes. The action on corners is
independent of the body. Partition the sorted 11,520 corners into S-orbits
and schedule the smallest index in each orbit. The exact target key is
(b, minimum index). A free body has 11,520 representatives. The solved-body
control has |S| = 48 and only 286 representatives. Its orbit sizes are
recorded in index-controls.json. The number of raw coloured states represented
by a key with corner-orbit size j is (576 / |S|) × j. These weights count
raw coloured states, including frames. They do not count canonical keys.

A complete scheduler must enumerate all canonical legal bodies, including
nonfree ones, exactly once. A body is canonical precisely when it is the
least body in its full orbit. Every full-state orbit maps to one such body,
and two corners over the same canonical body are equivalent precisely when
they are in the same S-orbit. Thus hashing bodies into shards partitions
keys without dropping targets. A shard is complete only when every
representative has a replayed ≤23 scramble, or an independently proved
equivalent coverage certificate. Empty masks never imply failure.

The legal raw domain is the even edge permutations, independent balanced
colourings on both 12-site centre palettes, and the 11,520 corners. The
native stabilizer chain in group_check verifies the corner/edge direct
projection and the A12 × A12 centre kernel. This gives transitivity on each
balanced colouring, with no extra coupling. This is computational group
evidence. The global enumeration and its linkage to a Lean theorem remain
unimplemented.

Run `python3 -B lower/h200/global_checker_target_index.py` to check
the nonfree/free controls, explicit orbit partition, full canonicalization
samples and Burnside count.

## Streaming schedule and frozen-region ingestion

The edge index is generated by pair_minimum.cpp from the 48 site actions
and their 12 edge-label choices. For each site action, the label making
the first edge zero is unique. Thus every edge orbit has a representative
with first edge zero. The native program visits all such even permutations
and retains the least image. The index has 416,888 rows with total orbit
mass 239,500,800. Its SHA256 is pinned by the scheduler. This is native
computation, not a kernel-certified exhaustive enumeration.

For each canonical edge, iterate the Cartesian product of the two balanced
centre ranks, retaining only the least body under the edge stabilizer.
The remaining stabilizer acts on the corner orbit as described above.
Disjoint edge ranges and centre-rank intervals partition the candidate
space. Filtering nonminimal bodies leaves exactly one representative of
each body orbit, since any transform improving a canonical edge must
fix that edge. TargetPartition.lean proves the abstract least-representative
uniqueness and equivalence result for an injective rank. Its instantiation
for the concrete native group action and rank enumerator remains open.

```sh
python3 -B lower/h200/global_checker_target_schedule.py /private/tmp/fto-edges.tsv --build
python3 -B lower/h200/global_checker_target_schedule_test.py /private/tmp/fto-edges.tsv
python3 -B lower/h200/global_checker_target_schedule.py /private/tmp/fto-edges.tsv --edge-start 0 --edge-stop 4 --pair-start 0 --pair-stop 8 --output /private/tmp/fto-body-range.tsv
```

A complete production run would require all edge indices and all
136,604,160,000 centre-pair ranks per edge, plus all retained corner
representatives. The code defaults to a small bounded range. No such
global run has been performed.

The coordinator's frozen independent region has 32 free edges and 256
distinct centre pairs per edge, so its 94,371,840 corners are distinct
full symmetry classes. The region ingestion script checks hashes,
legality, stabilizers, index order and screen provenance. Supply one or
more TSV files with SHA256(state bytes), state hex and solving scramble hex.
Only independently replayed ≤23 positives set bits. Repeated sources and
reversed order must yield the same ledger. Unknown means no supplied
witness, and has no exclusion meaning. The empty-region audit and synthetic
positive controls do not establish any new coverage.

The frozen coordinator input is copied under
`lower/h200/results/global-checker-target-ownership-v1/independent-region`.
Run `python3 -B lower/h200/global_checker_region_ingest.py REGION NEW_OUTPUT [WITNESSES ...]`.
The witnesses may be plain TSV or gzip TSV. To update a ledger, include the
previous output's witnesses.tsv.gz as an input. The script checks all source
witnesses, including duplicates, and reports the incremental new keys in
input order. It compares the final result against reverse and repeated input.
The frozen empty audit has zero credited targets. The separate synthetic
positive test is `python3 -B lower/h200/global_checker_region_ingest_test.py`.

## Counting the complete schedule

global_checker_target_burnside.py counts centre-pair orbits for each edge
stabilizer using Burnside's lemma. For each paired action, the fixed centre
assignments are counted by cycle constraints and a dynamic program on the
eight colour multiplicities. The edge stabilizer's fixed counts sum to a
multiple of its order. Free edges contribute 369,600² bodies apiece.
The independent full-state Burnside calculation multiplies fixed edge,
corner and centre counts for each of the 576 actions. Fixed edge counts
use cycle matching and permutation parity. The result is
56,800,010,473,823,856 body classes and 654,336,112,126,691,174,304
full-state classes. This is a census, not a proof of 23-turn coverage.
The counts agree with the coordinator's independent census.

```sh
python3 -B lower/h200/global_checker_target_burnside_test.py
python3 -B lower/h200/global_checker_target_burnside.py /private/tmp/fto-edges.tsv
```

The test compares small edge cases with brute force and all centre fixed
counts with the prior subgroup census. The full calculation requires the
edge index built above. Its group-action and legality inputs are
computational. The saved burnside.json contains the complete histogram.

## Streaming witness union

For large positive inputs use
`python3 -B lower/h200/global_checker_region_stream.py REGION NEW_OUTPUT [WITNESSES ...]`.
The same region checks and dual-model replay apply. A bounded verification
cache avoids replaying identical state/scramble pairs. SQLite stores the
best witness per integer target index, with deterministic shortest-then-
lexicographic tie breaking. Export is sorted by target index and includes
a compressed bitmap. Input order changes incremental attribution only.
The output directory must be new. Failed runs may leave a partial directory
without a final report. The stream does not resume partial runs.

The synthetic benchmark compares the stream against the reference reducer
with 64 unique solutions. On 4,096 rows with 4,032 repeats the saved run
took approximately 0.014 s vs 0.114 s. With 64 distinct rows the stream
took approximately 0.006 s vs 0.003 s. These small timings exclude region
construction and startup and are sensitive to caching. They do not predict
the cost of independently replaying a large set of distinct solutions.
Run `python3 -B lower/h200/global_checker_region_stream_bench.py`.

TargetFiber.lean proves the generic fibre step. Given an equivariant base
projection and a group action, all images in a chosen base fibre are exactly
the images under that base's stabilizer of any one transported state.
The action laws and the concrete FTO projection still require instantiation.

## Frozen 64-target witnesses and slack propagation

The constructive worker supplied all 64 independent screen targets. The
importer checks the framed forward scramble, reverses it to a solution and
replays both models. The prior Faster mask for the same frozen region was
empty. The region now has 64 witnessed targets and 94,371,776 unknowns.
Repeating the same source adds zero targets.

The 64 witnesses have lengths 21 (one), 22 (20) and 23 (43). For a seed s
with a solution of length n, every state reached by u with n + |u| ≤ 23
has solution inverse(u) followed by the seed solution. We enumerated all
paths within that slack, canonicalized the resulting states and replayed
the retained solutions. The 656 path occurrences yield 608 distinct full
symmetry classes, of which 544 are outside the frozen region. All have
trivial stabilizer in the 576-action group. This represents 350,208 raw
coloured states including frames, or 29,184 rotation classes. None of the
608 classes overlap the frozen explicit 4,906-state inventory. Other
historical coverage has not been fully reconciled.

TargetSlack.lean proves the general move-ball and symmetry transport rules.
IndependentRegionSlack.lean gives the seed bounds at their actual budgets.
IndependentNeighbors.lean separately kernel-checks all 608 explicit
canonical targets in packed batches. Its 38 bound theorems use only the
standard axioms listed in region-neighbors/lean-check.log. The generated
source is compared byte for byte to the replayed input by the bundle audit.
The link from external target coordinates to packed Lean literals is checked
by the generator and audit, not by a formal theorem about TSV parsing.

The neighbor files retain source key, move path and symmetry index for
each solution. The complete evidence and hashes are under region64 and
region-neighbors in the target-ownership results directory. Reproduce with
fresh output paths:

```sh
D=lower/h200/results/global-checker-target-ownership-v1
python3 -B lower/h200/global_checker_region_bundle_audit.py "$D"
python3 -B lower/h200/global_checker_region_neighbors.py "$D/independent-region" "$D/region64/solutions.tsv" /private/tmp/fto-neighbors-new
python3 -B lower/h200/global_checker_region_neighbors_audit.py "$D/independent-region" "$D/region64/solutions.tsv" /private/tmp/fto-neighbors-new "$D/region-neighbors/prior-indexed.tsv.gz" "$D/region-neighbors/prior-snapshot.json"
python3 -B lower/h200/global_checker_neighbor_lean.py /private/tmp/fto-neighbors-new /private/tmp/fto-neighbors-new.lean
```

Compile TargetSlack before IndependentRegionSlack using the Lean project
toolchain. Compile IndependentNeighbors with Fto.Sliced available.
These are finite positive certificates. Unknown targets remain open.

## Symmetry-aware target ingestion

`global_checker_region_transport.py` accepts framed-coordinate positive
witnesses in the same three-column format as the region stream. It first
filters on the complete edge orbit of the target region, then verifies
potential hits in both models. For noncanonical inputs it transports the
state and solution by the same checked move-conjugating symmetry.
The sparse union retains the least (length, solution, source digest,
line, symmetry index) record for each target. Source files are hashed
before and after ingestion. The audit reopens the hashed sources, replays
the selected transports and reconstructs the bitmap and body status.

Body status rows contain body index, witnessed corners, unknown corners
and first unknown corner (or `-` for a complete body). Indices refer to
the frozen region manifest. A skipped edge cannot belong to this region
under the checked symmetry action. No claim is made about the validity
or distance of a skipped state.

On the frozen region, the 64 seed witnesses, 64 propagated witnesses
inside the region, and 544 propagated witnesses outside it give 64
distinct targets and no complete bodies. Reversed and repeated ingestion
produces the same provenance and mask. Synthetic transformed copies
also recover the same 64 targets. This is an ingestion and provenance
check, not new global coverage. The previously generated Lean bounds
remain the formal certificates for these particular targets.

```sh
D=lower/h200/results/global-checker-target-ownership-v1
python3 -B lower/h200/global_checker_region_transport_test.py
python3 -B lower/h200/global_checker_region_transport.py "$D/independent-region" /private/tmp/fto-union-new "$D/region64/solutions.tsv" "$D/region-neighbors/inside-solutions.tsv.gz" "$D/region-neighbors/outside-solutions.tsv.gz"
python3 -B lower/h200/global_checker_region_transport.py "$D/independent-region" /private/tmp/fto-union-new "$D/region64/solutions.tsv" "$D/region-neighbors/inside-solutions.tsv.gz" "$D/region-neighbors/outside-solutions.tsv.gz" --audit
```

## Whole-body trial snapshot 6576

A frozen snapshot of the constructive trial contains 1,763 independently
replayed positive witnesses for body 6576. The target list is checked
against all 11,520 owned corners of that body. The remaining 9,757 are
unknown. The snapshot records complete input rows and hashes; the worker's
live files were left untouched. The snapshot is not a simultaneous
capture of the producer's files.

Ingesting these witnesses with the earlier 64-target screen yields 1,827
distinct targets, 65 partial bodies and no complete bodies. The audited
region has 94,370,013 unknown targets. These are native and 72-sticker
replays. No new Lean bounds are claimed for this snapshot.

A separate bounded propagation experiment enumerated every move sequence
through five turns from body 6576. Only that same owned body was reached
after canonical transport. All 1,921 path occurrences induce the same
corner action, which fixes all 11,520 corner assignments. Thus this
particular short-path mechanism added no targets. The finite action
enumeration is computational. The general witness extension remains
covered by TargetSlack. Other depths and source bodies remain open.

```sh
D=lower/h200/results/global-checker-target-ownership-v1
python3 -B lower/h200/global_checker_body_trial.py verify "$D/independent-region" "$D/body6576-snapshot"
python3 -B lower/h200/global_checker_body_slack.py "$D/independent-region" --body 6576 --depth 5
python3 -B lower/h200/global_checker_body_slack_expand.py "$D/independent-region" "$D/body6576-snapshot" /private/tmp/fto-expanded-new
python3 -B lower/h200/global_checker_body_slack_expand.py "$D/independent-region" "$D/body6576-snapshot" /private/tmp/fto-expanded-new --audit
```

The 1,763 positive targets in the snapshot are also covered by 111 packed
kernel-checked bounds in `Body6576Snapshot.lean`. The source was regenerated
byte for byte from the dual-model replayed witnesses. The recorded Lean
axioms are propext, Classical.choice and Quot.sound. This certifies these
specific targets, including the final partial batch, and leaves 9,757
corners of the body unresolved.

```sh
D=lower/h200/results/global-checker-target-ownership-v1
python3 -B lower/h200/global_checker_body_trial_lean.py "$D/independent-region" "$D/body6576-snapshot" lean/Fto/Lower/Body6576Snapshot.lean --check
(cd lean && LEAN_PATH=.lake/build/lib/lean /private/tmp/fto-lean-4.37.1/bin/lean -o /private/tmp/Body6576Snapshot.olean Fto/Lower/Body6576Snapshot.lean)
```

### Frozen splice union

The constructive base contains 2,020 targets, including every one of the
1,763 earlier snapshot targets. The final width-six closure adds 241
distinct targets, including the width-five additions. We independently
replayed all 241 source/window chains, checking frame, unchanged exterior
and equality of the midpoint body. The resulting body has 2,261 witnessed
corners and 9,259 unknown. The earlier 64-target region screen adds 64
distinct targets, giving 2,325 region targets and no complete bodies.

The final body union has 142 packed Lean bounds, compiled with only
propext, Classical.choice and Quot.sound. Source regeneration matches the
audited witnesses. This does not certify the remaining corners or claim
novelty against all global inventories.

```sh
D=lower/h200/results/global-checker-target-ownership-v1
F=lower/h200/results/family-wave
python3 -B lower/h200/global_checker_body_splice_audit.py "$D/independent-region" "$D/body6576-snapshot" "$F/body-pilot-audit-v1" "$F/body-splice-width6-closure-v1"
python3 -B lower/h200/global_checker_body_splice_lean.py "$D/independent-region" "$D/body6576-splice-union" lean/Fto/Lower/Body6576Union.lean --check
(cd lean && LEAN_PATH=.lake/build/lib/lean /private/tmp/fto-lean-4.37.1/bin/lean -o /private/tmp/Body6576Union.olean Fto/Lower/Body6576Union.lean)
```
