# Ownership across opposite-board trits

`TritOwnership.lean` proves a reusable common-edge lifting rule.
`FirstOwner.keep` retains the first source for each normalized block key.
`unique_keys` and `coverage_trits` show that the same retained list preserves
all offered points for every trit when equal keys give equal costed slices.
The equality premise includes the arrival cost and the chosen radius. It
must be established for the actual normalized blocks before pruning.

The native trit words use at most four signed face turns. `separate` checks
that two different trits have different edge endpoints when the common
starting edge has distinct labels. `Slices.all81_nd` combines this with
unique block keys and injectivity of a fixed word to show that all 81 layers
are disjoint. `all_count` sums the actual slice lengths. `all_covered_at`
accepts a joint distance certificate for each endpoint, so a B word already
included in the priced route need not be charged twice. `all_covered`
provides the simpler concatenated-word bound when that is available.

The theorem does not establish the producer's block keys, source costs, or
radius-table counts. Different final edge stabilizers must still be priced
on the final physical rows. Historical overlap needs separate accounting.

## Transport and propagation

`Slices.translated_trit` moves all owned layers through one second trit,
preserving physical cardinality and adding its actual word length to the
budget. `shiftedLayer_spec` gives the common physical edge for a fixed
first trit and a fixed continuation. `shiftedLayer_covered` supplies the
corresponding turn budget. These operations retain the original owners
and their slices, including any dependence on the first trit.

`TritPropagation.shifted_row` packages that layer as a native physical
row, given legality of its members. `shifted_walk` then applies the
existing maximum-over-edge-orbits walk theorem. It preserves a single
physical witness through each symmetry and move. The result is a lower
bound on the witnessed row at the final vertex, with the indicated
budget. It permits neither summing different maximizing walks nor
pricing at the initial stabilizer. Apply `row_class_bound` or
`stabilizer_price` with the final edge and a justified orbit partition.

The bridge is conditional on the priced slice certificates and legality.
It adds no measured physical coverage by itself. Distinct second
continuations can overlap, so their lengths cannot be summed without
another disjointness proof.

`TritExample.lean` checks a concrete two-block instance. A nine-turn
corner loop gives a second state on the same labelled edge. Its 81
trit images and the solved state's 81 images give 162 distinct physical
states, each within 13 turns. The example also packages each translated
two-state layer as a native row. The example does not provide a large
or globally fresh region. Compile `TritPropagation` into the same
temporary directory before checking `TritExample`.

## Partially overlapping arrivals

`TritMerged.Feed` permits multiple different priced lists at each
trit. It takes the exact union by full physical state before assigning
the normalized block key. Two arrivals with the same key may contribute
different states. `certified` proves distinctness and the common turn
bound, and `certified_membership` identifies the union exactly.
`hole_iff` identifies the remaining intersection of offer holes on a
fixed key. `complete_block` converts a no-common-hole proof into
coverage of every legal state in that block.

The feed requires physical edge alignment, key membership, legality,
per-offer distinctness and endpoint cost certificates. It supplies no
native no-hole proof. The list construction is a specification using
classical equality of full states, with no measured runtime claim.
Compile `TritOwnership` and `ArrivalUnion` into the temporary Lean
directory described above, then check `TritMerged.lean` with that
directory on `LEAN_PATH`.

From `lean/`, compile TritOwnership and OrbitMaximum into a temporary
directory with `lake env lean --root=../upper/construct23 -o DIR/NAME.olean
../upper/construct23/NAME.lean`. Set `LEAN_PATH=DIR` and run
`lake env lean -j1 ../upper/construct23/TritPropagation.lean`.

Run from `lean/` with `lake env lean -j1 ../upper/construct23/TritOwnership.lean`.

`Priced.Targets` accepts already priced physical endpoint lists. It pulls
those lists back for the common-edge proof and proves exact recovery by the
trit word. `target_union_nd` and `target_covered` then apply without adding a
second trit cost. The key is evaluated on the pulled-back state. The edge,
key, uniqueness and endpoint-cost premises must be supplied by the producer.

## Archived price convention audit

`native-trit-audit.json` records a light comparison of all 81 native trit words
and their full site permutations against the archived model. The B-centre
actions match `pair.in` in the same trit order. Summed radius prices match
`stresslift.in` for all ten cost layers using the archived retained-block
counts. This checks conventions and aggregate repricing, not individual
transported edge assignments or the correctness of the BFS distances.

To reproduce, compile `TritOwnership.lean` into a temporary directory as
`TritOwnership.olean` using `--root=../upper/construct23`, then run
`lake env lean --run ../upper/construct23/export_native_trits.lean` with
`LEAN_PATH` set to that directory. Pass the resulting TSV, archived `pair.in`,
`stresslift.in`, and `stress.json` to `audit_native_trits.py` in that order.

## Universal corner bank in both orders

`trit_corner_bank.py` replays all 725 existing universal bank words
against their labelled actions, then combines them with the 81 B trit
words in both orders. It charges the sum of the supplied word lengths
and retains routes of length at most 23. On the solved coloured state,
each order yields 17,701 physical states. Their union has 21,090,
including 3,389 absent from the bank-then-trit order. The comparison
uses all 60 sites. These are supplied-route costs and raw states.
Historical overlap and full symmetry novelty are unmeasured.

`trit-corner-bank.json` records the input hash, minimum supplied-cost
histogram and 32 replayed reverse-only witnesses. `TritCornerSample.lean`
checks eight of those witnesses and their pairwise distinctness in Lean.
The complete numerical union is computed by the Python audit.

Reproduce from the repository root with

```sh
python3 -B upper/construct23/trit_corner_bank.py --output /tmp/trit-bank.json --lean-output /tmp/TritCornerSample.lean
```

The generated Lean file imports `TritOwnership` and needs its compiled
module on `LEAN_PATH` when checked.

## Regular corner action

`corner_regular.py` verifies a 11,520-entry parent certificate for
the native permutation action on the 24 corner sites. Each parent
is an earlier word followed by a generator. The verifier checks
closure under all 16 signed turns and checks that all 11,520
permutations have distinct images on the solved coloured corners.
The latter establishes a trivial stabilizer for this action.

Consequently the corner action is free on every legal corner
configuration. If a legal corner state is the solved state followed
by g, and p and q agree on it, the solved images of gp and gq agree.
The certificate gives gp = gq, and cancellation gives p = q.

For the bank/trit experiment, each bank word fixes every body site.
Both orders at a given trit therefore have the same body action.
Different trits have different edge actions, and legal edges have
distinct labels. At a fixed trit the corner-site permutation exactly
determines collisions by the freeness argument. Thus the 21,090-state
union and its cost histogram apply to the supplied words from any
legal starting state, with the starting state's cost charged separately.
The count is physical, with no symmetry or historical novelty claim.
The group certificate and this numerical count are checked in Python.
The universal freeness statement is not yet kernel-proved in Lean.

```sh
python3 -B upper/construct23/corner_regular.py --output /tmp/corner-regular.json
```

Use `--build` to regenerate the parent certificate in generator order.
The certificate hash and bank histogram are in `corner-regular.json`.
