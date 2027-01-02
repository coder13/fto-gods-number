# Constructive waves 52–56

The five waves add 863 distinct full-state symmetry orbits to the pinned
indexed receipt bank, covering 935 oriented corners in fixed body frames.
Ten indexed gap lists close: 441, 443, 450, 469, 579, 605, 627, 630, 650
and 658. These are indexed closures, conditional on the existing non-gap
coverage and gap index completeness. They do not establish the global bound.

Waves 52 and 53 used bounded positive-only CPU search for 138 targets.
Wave 54 transferred one- and two-turn splices from those words, adding
330 entries. Wave 55 repeated the transfer from 54, adding 338. Wave 56
allowed one additional neighbor after a splice and added 57. A further
bounded transfer from 56 found zero new indexed entries. Search timeouts
were never treated as distance exclusions.

Each nonempty wave has a replayed, Lean-checked `RoundNGaps.lean` and
`roundN_hits.tsv`. The native and physical models replay all words.
The aggregate audit checks distinct full states and counts stabilizer
images. The individual splice audits check the pinned full-body and
full-state inventories. Live external inventories are outside the audit.

```sh
python3 -B upper/construct23/body_pilot/constructive_wave_audit.py
python3 -B upper/construct23/body_pilot/near_splice_audit.py 54
python3 -B upper/construct23/body_pilot/near_splice_audit.py 55
python3 -B upper/construct23/body_pilot/near_splice_audit.py 56
python3 -B upper/construct23/body_pilot/near_splice.py --round 56 --sources 54 55 --third
cd lean
for n in 52 53 54 55 56; do
  LEAN_NUM_THREADS=1 lake env lean -j1 ../upper/construct23/Round${n}Gaps.lean || break
done
```

## Extension through wave 59

The second bounded batch solved 180 targets across 12 indexed families.
Passes at 3, 15 and 90 seconds produced 154, 22 and 4 witnesses.
Splicing these with one further neighbor added 126 in wave 58 and 17
in wave 59, with no additional complete indexed family in those two waves.

The separate `constructive-wave-audit59.json` verifies **1,186 distinct
full-state orbits**, **1,371 fixed-body oriented corners**, and **22 newly
closed indexed gap lists** across waves 52–59. The same scope limits apply.
The four priorities 189, 199, 203 and 251 are among the closures.

```sh
python3 -B upper/construct23/body_pilot/constructive_wave_audit59.py
for n in 57 58 59; do
  python3 -B upper/construct23/body_pilot/near_splice_audit.py "$n"
done
```

## Full-family certificates

The reconstruction trace recovered all 11,520 corner words for each of the
22 newly closed indexed families without supplemental repairs. The separate
`waves-family-bundle/` contains the complete ledgers, generated Lean sources
and hashes. All 22 compiled through `family_proofs.checked`, which replays
each word in both models and checks the theorem's axiom list.

The body audit verifies 22 distinct body orbits outside the pinned 3,213
completed-body inventory and local family bundle. They contain 253,440
fixed-body rows, 183,058 full-state symmetry orbits and 105,062,400 raw
framed states across their body images. Other partial coverage may overlap.
These are certificate scope counts, not a count of globally new states.

Reproduce the trace and kernel checks from the repository root with the
project toolchain on PATH

```sh
rows="189 199 203 251 370 380 441 443 450 469 549 551 579 605 608 627 630 632 644 650 658 659"
python3 -B upper/construct23/family_proofs.py --work /private/tmp/new-wave-trace \
  --out /private/tmp/new-wave-output --ring --partial-only $rows
cd lean
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/construct23/body_pilot/certify_wave_families.py \
  /private/tmp/new-wave-trace ../upper/construct23/body_pilot/waves-family-bundle
cd ..
python3 -B upper/construct23/body_pilot/wave_family_audit.py
```

The full-family theorem covers legal states in the specified body orbit under
the project's free-frame and symmetry conventions. This collection does not
cover every regular FTO position.

## Waves 61–66 and independent neighbor import

The next direct batch closed 11 families. Its 153 witnesses seeded 25
further entries and then 10 more. The independently supplied neighbor
audit contributed 93 replayed short words, which seeded 313 and 14
further entries. No 24-turn word was accepted as a 23-turn certificate.

The aggregate through wave 66 contains 1,794 distinct indexed full-state
orbits, 2,022 fixed-body oriented corners and 33 newly closed indexed lists.
One wave-62 entry overlaps a separately frozen target panel. The aggregate
is relative to prior indexed hits, so it is not a count of globally new states.

The 33 full-family Lean certificates are split between
`waves-family-bundle/` and `waves-family-bundle63/`. The latter adds 11
distinct bodies, 126,720 full-state orbits and 72,990,720 raw framed states
to the former bundle's scope. Both bundles were checked against the pinned
completed inventories and each other. No global bound follows.

```sh
python3 -B upper/construct23/body_pilot/constructive_wave_audit66.py
python3 -B upper/construct23/body_pilot/import_neighbor_audit.py
python3 -B upper/construct23/body_pilot/wave_family_audit63.py
python3 -B upper/construct23/gap_certificate.py --custom 64
```

## Wave 67 and independent bridge through 72

The next 12 bodies were selected by ascending missing representatives times
body stabilizer, excluding pinned complete inventories. All 186 targets
were solved (174 at 3 seconds, 10 at 15 and 2 at 90). The full-family
reconstruction and Lean checks produced 12 additional complete certificates
in `near-wave67/bundle/`. Their scope is 138,240 full-state orbits and
79,626,240 raw framed states. The prior two bundles and pinned inventories
have no body-orbit overlap with these 12.

Independent bridge inputs supplied two short witnesses in wave 68 and
49 of 81 in wave 71. The other 32 wave-71 entries were already indexed.
Splices added 43, 2 and 309 entries in waves 69, 70 and 72. A later
propagation candidate was already indexed and adds zero credit.

The aggregate through 72 contains 2,385 distinct indexed full-state
orbits, 45 newly closed indexed lists, and 45 full-family Lean certificates
across the three bundles. Other live inventories are outside the audit.
This remains a small subset of all regular FTO states.

```sh
python3 -B upper/construct23/body_pilot/constructive_wave_audit72.py
python3 -B upper/construct23/body_pilot/wave_family_audit67.py
for n in 67 68 69 70 71 72; do
  python3 -B upper/construct23/body_pilot/near_splice_audit.py "$n"
done
```

## Pooled entrances through wave 88

Pooling one-turn entrances and commuting-prefix reductions from the certified
families produced four more full-body certificates after wave 72. The new
bodies are in `neighbor-wave{75,80,83,84}/bundle/`. The next pooled screen
found 1,131 missing corner representatives in its best candidate, above the
bounded direct-search threshold, so the chain stopped.

The 49-body union has a Lean theorem in `PooledFamilies.lean` proving the
23-turn bound for any legal state in that union. Its global covering premise
is unproved and the union does not cover the whole puzzle. The union has
564,480 fixed-body corner rows, 494,098 full-state symmetry orbits and
284,221,440 raw framed states. These are scope counts, not globally new
coverage. Full-state overlap with other partial methods remains possible.

The indexed audit through wave 88 contains 2,560 distinct full-state orbits,
2,792 fixed-body oriented corners and 49 newly closed indexed lists relative
to the pinned indexed baseline. The 18 candidates in the corrected external
queue were all already indexed, so add zero indexed credit. All 18 were
replayed in both models. The audit does not establish global coverage.

```sh
python3 -B upper/construct23/body_pilot/constructive_wave_audit90.py
python3 -B upper/construct23/body_pilot/pooled_family_inventory.py
cd lean
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/construct23/body_pilot/pooled_union_proof.py /private/tmp/fto-pooled-union49-replay --compile --stage 49
```

## Row 14 and union 50

Wave 91 closed the 15 missing indexed representatives of row 14
(7 at a 3-second budget, 8 at 15 seconds). Full reconstruction and Lean
certification establish one additional complete body. The 50-body union
has 576,000 fixed-body rows, 505,618 full-state symmetry orbits and
290,856,960 raw framed states. These remain conditional scope counts.
`PooledFamilies50.lean` was checked against the previous 49 compiled
modules and the new Family14 module. Its global covering premise is open.

```sh
python3 -B upper/construct23/body_pilot/pooled_family_inventory.py 50
python3 -B upper/construct23/body_pilot/constructive_wave_audit91.py
cd lean
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/construct23/body_pilot/pooled_union_proof.py /private/tmp/fto-pooled-union50-replay --compile --stage 50
```

## Bounded repairs and pooled union 55

Wave 92 solved 61 of 68 targets within 15 seconds per attempt.
The seven remaining targets were frozen for a separate 30-second retry.
Six succeeded, and a single 90-second retry in wave 95 solved the last.
Rows 90, 158, 229 and 186 were fully reconstructed, dual-replayed and
kernel-checked. Waves 93 and 96 contributed 89 and 15 indexed splice
receipts. The five externally supplied row-106 witnesses were all new
against the pinned indexed ledger, leaving 42 indexed gaps in that row.

The pooled screen from 54 families selected row 233 with six missing
representatives. All six were solved in bounded 3, 15 and 90 second stages.
The complete family passed native, physical and Lean checks.

The 55-family union covers 633,600 fixed-body rows, 563,218 full-state
symmetry orbits and 324,034,560 raw framed states. These are conditional
scope counts. The indexed audit through wave 98 reports 2,756 distinct
orbits and 55 newly closed indexed lists relative to its pinned baseline.
The two counts overlap and must not be added. No global covering theorem
has been established.

```sh
python3 -B upper/construct23/body_pilot/constructive_wave_audit98.py
python3 -B upper/construct23/body_pilot/pooled_family_inventory.py 55
cd lean
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/construct23/body_pilot/pooled_union_proof.py /private/tmp/fto-pooled-union55-replay --compile --stage 55
```

## Row 178 and union 56

The next pooled screen found row 178 with ten missing representatives.
Three solved at 3 seconds, five at 15 seconds and two at 90 seconds.
Its full ledger and the 56-family union passed Lean checks. The union
contains 645,120 fixed-body rows, 574,738 full-state symmetry orbits and
330,670,080 raw framed states. The next one-turn pooled screen still had
at least 1,131 missing representatives per candidate, so it was stopped
before direct solving. No global covering theorem follows.

```sh
python3 -B upper/construct23/body_pilot/pooled_family_inventory.py 56
cd lean
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/construct23/body_pilot/pooled_union_proof.py /private/tmp/fto-pooled-union56-replay --compile --stage 56
```
