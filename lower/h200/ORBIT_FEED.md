# A Lean check for every complete family

From the repository root, use Python 3.10 or later and the Lean version
pinned by the repository. The local command is

```sh
JOBS=3 bash lower/h200/verify_orbit_feed.sh
```

No search engine, GPU or network service is needed once Lean and its
dependencies are installed. The script keeps new inputs, generated
proofs and logs under a fresh `data/lower/orbit-replay.*` directory.
The default is two Lean processes. The optional `UNTIL` Unix timestamp
limits the parallel proof stage. Interrupted and partial runs do not
yield a successful verification. The original full native and physical
replays remain available through `verify_lower.sh` and `verify_census.sh`.

## What the theorem means

A body specifies the 12 edge sites and 24 centre sites in the native
model. For each listed body the new checker asks Lean for the proposition

```lean
example {s : State} (hs : legal s) (hb : Fibre.sameBase s (readSite bodyLiteral)) :
    within s 23 := OrbitFeed.B0000.covered hs hb
```

Here the example uses family zero. The checker supplies a concrete
literal constructed directly from the feed and substitutes the indexed
theorem name. Only sites 24 through 59 participate in the body equality.
The corner table is complete for all legal starts. Each theorem bounds
the distance for every such start having the specified body.

## Where the savings come from

1. [The importer](orbit_feed.py) reconstructs the 81 handoff ledgers
   and 1,357 later ledgers, including 15 historical files requiring
   reconstruction. IDs 1438 through 1445 refer to the eight neighbours,
   1446 to the solved body and 1447 to the body of order-six entry 33.
   The importer checks the native body and requires distinct body orbits.
2. [The generator](orbit_multi.py) groups bodies with exactly the same
   ordered stabiliser actions. Actions fixing a body permute its 11,520
   corner rows. A solution for a representative suffices for its entire
   orbit. The routing proof sends symmetry images to the full ordered
   table by a network of swaps. This proof is independent of the body.
3. [Lean](../../lean/Fto/Lower/OrbitMulti.lean) checks 23 reusable
   routing plans. Each use still proves that the chosen actions fix the
   specific body. Lean replays the representatives, including their
   terminal frames, and verifies the length bound. There are 2,188,216
   representative words for 16,680,960 corner rows across the 1,448 bodies.
4. [The runner](orbit_check.py) checks 193 groups in fresh Lean processes,
   adding the concrete statements independently. It checks the axiom list
   for every conclusion. The 23 plan modules are dependencies. A module
   count alone would be insufficient to establish family coverage.
5. [The report](orbit_report.py) checks each receipt against the proof
   sources, input bytes, assertion text and axiom output. It independently
   recomputes the stabilisers and compares their multiplicities and the
   representative counts with [Burnside counting](orbit_plan_count.py).

For a fixed body with stabiliser H the number of required rows is
the sum, over h in H, of the number of corners fixed by h, divided by
the order of H. Two plans with the same group order can have different
actions. The generator shares only equal action lists.

## Evidence and limits

The [archived run](results/orbit-1448/) contains a feed listing, index,
manifest of source and assertion digests, progress log, summary and
cross-check report. The feed's relative paths refer to the reconstructed
ledger directory. The intermediate copies are generated from the frozen
evidence in this repository. The semantic comparison uses the ordered
conclusions and per-order counts, since regenerated gzip metadata may
vary between Python versions. Raw file hashes bind the original run.

A digest cannot replace kernel checking. The runner expects the generated
Lean sources from this repository and uses a new directory per run. It
is not designed to execute untrusted third-party Lean programs. The
proofs do not verify every unused nonrepresentative word. They also do
not prove the numerical census, that the selected bodies exhaust the
puzzle, or that any position needs 24 moves.

To exercise rejection paths in an existing run, replace WORK with its
directory and use

```sh
python3 -B lower/h200/orbit_negative.py WORK/feed/feed.tsv WORK/proofs
```

The control rechecks a valid group. The mutations swap a body, change a
packed move, delete a family, or substitute a ledger digest. The original
artefacts remain untouched.
