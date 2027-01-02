## Inventory correction

The earlier 61,174 and 49,529 novelty estimates below used incomplete
inventories and are superseded. Against
`lower/h200/results/global-return-completed.tsv` (2,541 bodies), all 12
two-entry certified bodies, the multi-parent body, and five of six one-turn
bodies were already complete. All 29 near two-entry candidates also match.
The remaining one-turn body is gap row 212, whose sole indexed gap was already
covered by a prior hit. Thus the one-turn and two-entry experiments add zero
indexed coverage against the full pinned baseline and listed hits.

The seven bodies in `global-checker-seven-v1` match zero-based rows
101, 276, 472, 984, 1504, 2252 and 2361 of the completed manifest for IDs
0, 1, 3, 5, 16, 22 and 24 respectively. Their alternate Lean certificates
remain valid. Their net new coverage is zero.

See `seven-full-inventory.json`, `full-inventory-audit.json` and
`original-two-gap-overlap.json` for hashes, matches and scope. Counts for
bodies absent from the pinned gap index are upper bounds on novelty, since
other coverage may exist. Inventory completion is assumed. The partial
two-entry certificate contains 11,443 verified lanes and 77 unresolved lanes.
Of the verified lanes, 11,428 lie outside the indexed baseline gaps and 15
were already indexed hits. It adds zero indexed gaps and does not certify the
whole body. No global bound follows.

# Fixed-body 23-turn pilot

Body 6576 is one of four distinct-edge bodies selected by the deterministic
hash order in `prepare.py` from the independent 32-edge region. The first 64
corners per body were a calibration sample. Only body 6576 was completed.
A body fixes the 12 edges and both centre palettes, leaving 11,520 corner
assignments. The proof uses the project's regular-state model and free
rotations. It does not prove the entire independent region or global bound.

## Result

`body6576/ledger.txt.gz` contains 11,520 replayable words in sorted corner
order. The native and geometric models both replayed every word. The archived
Lean modules prove `Fto.Examples.BodyPilot6576.orbitCovered`, with only
propext, Classical.choice and Quot.sound as axioms. The theorem covers legal
states with the same body, and transports this guarantee across the project's
symmetry orbit of the body. The source hashes are in `body6576/lean/manifest.json`.
The uncompressed ledger SHA-256 is
`575871719881f07455c7daa980f1fb759fadd88a519c684135a1ca4af6631c12`.

| Stage | Attempts | Witnesses |
|---|---:|---:|
| Reused calibration | 64 | 64 |
| Direct, 3 seconds | 11,456 | 11,291 |
| Retry, 15 seconds | 165 | 136 |
| Retry, 90 seconds | 29 | 28 |
| Final bounded retry, 300 seconds | 1 | 1 |

The 16 symmetry-diversified 3-second attempts found no additional word.
Timeouts are unknown distances. The last target was solved in 20.24 seconds
on the final retry. `unresolved.tsv` is the input to that final retry, and
therefore still lists its one target. The final unresolved count is zero.

`audit.json` records 11,520 distinct full-state orbits and zero overlap with
the frozen residual23 indexed bank, full bodies, three panels, and Global
target11 universe. This is snapshot-relative credit. Other workers' changing
or unmaterialized inventories are outside the comparison. There is no
extrapolation to global coverage.

## Cost

The first pass took 3,746.92 s wall time, or 3.01 new witnesses/s. The 15-,
90- and 300-second retry stages took 1,130.933 s, 403.004 s and 21.11 s.
The unsuccessful symmetry test took 48.96 s. Certificate generation and
Lean compilation took 29.51 s, the full-state overlap audit 13.231 s, and
independent archived Lean replay 27.35 s. The measured serial stage sum is
5,421.018 s, about 1.51 hours or 2.13 completed positions/s, including the
64 reused positions. This sum excludes their earlier shared calibration cost,
file preparation and manual overhead. Allocating 64/256 of the calibration's
97.2 s solve stage adds 24.3 s. The earlier calibration also took 9.1 s for
its Lean check. These are local CPU results, and a single body cannot price
the tail of the whole puzzle.

The same 256 calibration targets took 97.2 s with direct 3-second search and
15-second retry, versus 134.01 s with 50 ms, 250 ms, 3 s and 15 s stages.
Equal-cost substitutions of two or three consecutive turns produced no
new full states from the 256 words. Neither observation excludes other
shared-certificate methods.

The six independently supplied timeout fixes all overlap direct receipts.
`fix-audit.json` records their exact identities and stages. Indexed Luna
receipts from rounds 49–51 were transported and Lean checked separately.
Rounds 49 and 51 overlap frozen Global residuals. Of six round-50 receipts,
one overlaps the frozen Global universe and five are new against that
snapshot and the frozen constructive inventories. See `round-audit.json`.
These are separate from body 6576.

## Reproduction

From the repository root, with the project's Rust target-cpu binary and
pruning tables already built:

```sh
python3 -B upper/construct23/body_pilot/report.py
python3 -B upper/construct23/body_pilot/audit_fixes.py
python3 -B upper/construct23/body_pilot/round_audit.py
python3 -B upper/construct23/body_pilot/body_audit.py
```

To independently compile the archived theorem, use a new temporary directory
and the project's Lean toolchain:

```sh
LEAN_NUM_THREADS=1 python3 -B upper/construct23/body_pilot/replay_archive.py \
  upper/construct23/body_pilot/body6576 /tmp/new-fto-body6576-replay
```

To regenerate sources from the ledger and independently check all native,
geometric and Lean witnesses, run:

```sh
LEAN_NUM_THREADS=1 python3 -B upper/construct23/body_pilot/certify_body.py \
  upper/construct23/body_pilot/body6576 /tmp/new-fto-body6576-build --compile
```

The stored target files and logs preserve exact search inputs and results.
`prepare.py` and `full.py` generate new pilot inputs; `retry.py` runs
only the unresolved first-pass targets. Search output paths must be new.
The final single-target retry is recorded in `retry300.tsv` and its logs.
A second long direct search is unnecessary for proof replay. No GPU or paid
resources were used.

## Neighbor transfer

The selected neighboring body was chosen by hashing the canonical bodies
of the 16 one-turn neighbors, before inspecting solution lengths. This is a
deliberately adjacent test, not an independent uniform body sample.
`neighbor6576-prefix5/selection.json` records the selection. Transferring
the complete source body's words and combining an incoming turn with a
commuting prefix covered 4,770 of 11,520 corners. A full-permutation prefix
ball through depth 4 added zero, and depth 5 added one. The final 4,771
distinct states were replayed in both models and checked by Lean. The
remaining 6,749 are unknown for this method. The archived 19 Lean modules
and their hashes are in `neighbor6576-prefix5/lean/`.

The depth-5 transfer took 2.38 s wall time, excluding construction of the
source body. Certificate generation and Lean checking took 171.43 s.
The frozen indexed, panel, Global and full-body inventories checked had zero
overlap with these 4,771 states. This is about 27.4 verified states/s for the
incremental transfer and certificate stages. Charging the original source
body's roughly 1.5 hours to this single transfer removes most of that
advantage. Multiple useful neighbors would be needed for amortization.

An exact oriented-body entrance enumeration through six turns found just one
distinct corner-site action from the selected neighbor back to 6576.
The frozen 111-body bundle had no other source reachable within four turns
under the tested symmetry transport. These are limited negative tests.
No neighboring full-body closure or global coverage claim follows.

```sh
python3 -B upper/construct23/body_pilot/neighbor_archive.py \
  upper/construct23/body_pilot/neighbor6576-prefix5 --compile
python3 -B upper/construct23/body_pilot/body_entrances.py \
  upper/construct23/body_pilot/neighbor6576-prefix5 --depth 6
python3 -B upper/construct23/body_pilot/source_reach.py \
  upper/construct23/body_pilot/neighbor6576-prefix5 --depth 4
python3 -B upper/construct23/body_pilot/neighbor_overlap.py
```

To reproduce transfer, run `neighbor_transfer.py NEW_DIRECTORY 5`, then
`certify_neighbor.py NEW_DIRECTORY NEW_TEMP_DIRECTORY --compile`.
The output directories must be new.

## Four-neighbor comparison

The four targets are distinct body orbits selected by hash among the
one-turn neighbors of the completed body 6576. The source is shared across
all four. Their Lean-checked full-state counts are 4,771, 5,799, 5,069 and
5,801. The union is 21,440 distinct additional states, with zero overlap
against the frozen indexed, panel, full-body and Global inventories checked.
None of the four is a complete body. These are conditional neighbor results
and do not estimate the yield on independent bodies.

Transfer and certificate/replay stages total 772.87 s, about 27.7 additional
states/s with the source already available. Charging the source's measured
5,421.018 s once gives a 6,193.888 s serial stage sum and 32,960 verified
states including the source, about 5.3 states/s. The sum excludes preparation,
manual work, failed initial Lean builds and the shared calibration allocation.
See `economics.json` for stage times and `neighbor-union.json` for deduplication.
The final raw-state union for body 6576 is 11,520. All 102 distinct external
retry and experimental receipts examined overlap the direct bank. See
`body6576/final-union.json`.

## Predeclared held-out test

`heldout82-roster.json` pins the 82 exact representative bodies in the
older archive. `heldout_plan.py` chooses a parent by hash and then selects
a distinct neighboring body by hash, excluding the four prior target orbits.
The frozen `heldout-plan.json` selects parent row 204. Archive metadata and
hash compatibility passed. Results of the predeclared test are below.

```sh
python3 -B upper/construct23/body_pilot/neighbor_union.py
python3 -B upper/construct23/body_pilot/economics.py
python3 -B upper/construct23/body_pilot/union_6576.py
python3 -B upper/construct23/body_pilot/heldout_plan.py
```

## Held-out result

The hash-selected parent 204 and its predeclared neighbor yielded 10,554
of 11,520 corners using the existing parent words and charged entrances.
All 10,554 were checked in the native and geometric models and by Lean.
There was no new direct search. Source decoding and dual replay took
0.816 s, source Lean replay 7.402 s, and transfer and dual replay 1.762 s.
The separate Lean certificate/audit stage took 385.97 s wall time. The
measured serial stage sum is approximately 396 s, or 26.6 verified corners/s,
excluding historical parent generation, whose cost is unknown.

A separately labeled post-hoc search through other archived parents added
3 corners at entrance depth 3 and 4 at depth 4, with the former contained in
the latter. The four additional words passed both models and Lean. The
depth-4 search took 4.46 s, excluding source construction and certification.
The union is 10,558, leaving 962 unknown. This supplementary result is
conditional on the existing archive and is outside the blind test.

The target body orbit differs from the four prior neighbors and all
archived complete bodies. The full-state audit found no overlap with the
frozen residual inventories. Live inventories of other workers are excluded.
The result does not certify the whole body or establish a global bound.

The predeclared plan, selection, words, provenance, compressed Lean sources
and hashes are under `heldout204/`. Reproduce the blind transfer with
`heldout_transfer.py NEW_DIRECTORY`, then run `certify_neighbor.py
NEW_DIRECTORY NEW_TEMP_DIRECTORY --compile --stem Heldout204` with the
project Lean toolchain. The post-hoc route study is in
`heldout_supplement.py`; `heldout_union.py` replays and audits the saved
results. The supplement script requires the saved blind result and a new
supplement output directory.

## Universal one-turn closure

A geometry-only selection of the target with the most distinct adjacent
archived parents selected a body for which row 57 alone suffices. The incoming
turn is 13 in the parent's frame. All 11,520 source words admit the charged
turn, using a commuting same-face cancellation for the 965 length-23 words.
No prefix search or direct solve was needed. Both the one-parent and the
multi-parent variants passed packed Lean checks. They cover the same body
and receive credit once. See `single-parent57/` and `multi-parent-run/`.

The universal screen tests each incoming move against every length-23
word in each of the 111 frozen source ledgers. It found 48 successful
parent/move pairs and six new body orbits after excluding prior local bodies.
Every candidate was materialized, dual-replayed and checked in Lean under
a distinct module name (`ClosureBody0` through `ClosureBody5`).
The six bodies contain 69,120 oriented corner rows but only **38,010**
distinct full-state symmetry orbits. Their respective orbit counts are
1,474, 11,520, 11,520, 11,520, 988 and 988. One orbit overlaps the frozen
indexed inventory, leaving 38,009 new relative to that inventory.
The separately certified row-57 target adds 11,520, giving 49,529
snapshot-relative distinct additions. Other live inventories were not
subtracted. This is not global coverage.

The screen, materialization, six certificate builds and full-state audit
took approximately 1.4, 7.4, 180 and 74 seconds respectively, excluding
historical source generation. The next-wave screen of the seven new bodies
found no additional body orbit under the same simple rule. The geometry
selection favors highly connected bodies and does not estimate yield on
arbitrary bodies.

Reproduction from the repository root with the project Lean toolchain:

```sh
python3 -B upper/construct23/body_pilot/multi_parent_plan.py
python3 -B upper/construct23/body_pilot/one_turn_closure.py
python3 -B upper/construct23/body_pilot/closure_build.py NEW_DIRECTORY
python3 -B upper/construct23/body_pilot/certify_multi.py \
  NEW_DIRECTORY/0 NEW_LEAN_ROOT --compile --archive --stem ClosureBody0
python3 -B upper/construct23/body_pilot/closure_audit.py
python3 -B upper/construct23/body_pilot/next_wave.py
```

Repeat certificate compilation for indices 1 through 5 with separate
Lean roots and corresponding stems. The audit replays the saved
`closure-six/` artifacts and checks their source hashes. Source selection
and proof generation are distinct from verification of the saved Lean
modules.

## Two-turn entrances and complementary coverage

`BoundaryTransfer.lean` proves soundness of commuting-prefix adjustment,
same-face merging and spare-turn transfer for arbitrary labelled states.
Its executable `adjust` checks commutation on all 60 sites. The theorem
`adjustedBoundary` converts a successful adjustment of a source solution
into a 23-turn solution of the neighboring state.

A separate two-turn screen used the 111 pinned complete parents. It charged
both incoming moves and searched exact full-site prefix actions through
three source moves, with a depth-four permutation ball. Of 24,864 ordered
different-face entrances, no new body passed the strict universal test.
Allowing at most eight missed oriented corners per entrance produced 29
candidate bodies. Intersecting the missing masks over all qualifying
entrances and symmetry transports completed seven bodies. A bounded
post-hoc search of the remaining gaps using existing parents and entrances
of length at most three completed five more. The other 17 bodies have
55 unresolved oriented corners in total and receive no complete-body credit.

| Stage | Complete bodies | Distinct full-state orbits |
|---|---:|---:|
| Two-turn union | 7 | 26,578 |
| Short-entrance supplement | 5 | 34,596 |
| **Combined** | **12** | **61,174** |

All 138,240 oriented rows of the 12 completed bodies were dual-replayed
and packed into Lean proofs. The full-state audit checks distinct body
orbits against the pinned complete bodies and earlier local results,
and compares full-state orbits with the frozen indexed, panel and Global
inventories. No overlap with those frozen inventories was found. Body
stabilizers make orbit counts smaller than oriented row counts. Live
external inventories are excluded from the novelty claim.

The near screen took 82.39 s, union 11.83 s, initial materialization 8.40 s,
supplement search and materialization 2.17 s and 6.24 s, Lean builds 329.70 s,
and full-state audits 146.49 s. The serial stage sum is about 587 s,
or 49 s per completed body. Historical generation of the 111 source
certificates is excluded and unmeasured here. This is a geometry-selected
archive experiment, with no prediction of global completion rate.

`two-entry-masks/` records oriented unresolved masks, hashes and Lean
module linkage. The two completed-body directories contain words,
provenance, packed ledgers, Lean sources, hashes, and build receipts.
The other masks have no complete-body Lean claim.

```sh
cd lean
lake env lean -j1 ../upper/construct23/BoundaryTransfer.lean
cd ..
python3 -B upper/construct23/body_pilot/two_entry_screen.py --max-missing 8
python3 -B upper/construct23/body_pilot/two_entry_union.py
python3 -B upper/construct23/body_pilot/finish_two_entry.py
python3 -B upper/construct23/body_pilot/two_entry_masks.py
python3 -B upper/construct23/body_pilot/two_entry_audit.py
python3 -B upper/construct23/body_pilot/two_entry_finished_audit.py
```

The screen prints JSON. For a fresh reproduction, save its output as
`two-entry-near-screen.json`, save the union result before running the
supplement, and use new output directories for materialization and Lean
compilation. The saved proof-build receipts record the executed checks.
