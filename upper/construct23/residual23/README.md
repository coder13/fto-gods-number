# Target-owned constructive screen

## Scope and results

All words use the native 16 directed face turns, with a free final frame.
Target IDs are SHA-256 of the exact 60-site bytes. Symmetry comparisons
use the full state, including both centre palettes.

| Panel | Targets | 3 s | 15 s additional | 90 s additional | Unknown |
|---|---:|---:|---:|---:|---:|
| Original constructive panel | 64 | 61 | — | 3 | 0 |
| Frozen Global target-owned residuals | 492 | 471 | 19 | 2 | 0 |
| Independent edge-region screen | 64 | 64 | — | — | 0 |

The first panel selects four unresolved representatives from each of 16
families at revision `edb9276`. The pinned selection is reproduced by
`panel.py`. The Global panel reconstructs the 1,053 full-state orbit keys
in the frozen target11 manifest, subtracts the 561 baseline keys and all
route keys, and searches the remaining 492. The manifest is copied
unchanged and compressed under `fresh/`. Its uncompressed SHA-256 is
`1a32bf9ffd599d7909affe1ce5197e849b10c430283e3fbe42c54f55f437142b`.
The residual target SHA-256 is
`67a44721aeb90405dc367af69ca42a38071fcfe70f1b0c9311958f71801d4259`.

The independent input is the producer-independent sample from
`goal-your-job-is-to-follow/work/pivot-review/independent-region`. Its
manifest describes 32 free edge classes, 256 balanced centre pairs per edge
and 11,520 corners per body. The 64 targets are two sampled targets per edge.
The copied input hashes are in `independent/manifest.json`; the body and
corner tables are losslessly compressed. This sample does not certify the
94,371,840-position region.

All positive words are checked on both native and physical models and in
Lean. The `scrambles.tsv` files give a solved-frame index and inverse word
for each target. A timeout has no exclusion meaning. `screen.tsv` records
the initial 3-second attempt, and `final.tsv` gives the final witness stage.
The fresh retry attempts and timings are in `fresh/retry-screen.tsv`.
`unsolved.tsv` is the initial residual list; `final-unsolved.tsv` is empty
when all targets have a verified witness.

## Ownership and cost

The local frozen comparison contains 4,906 full-state indexed receipts and
111 complete family bodies. The two new panels have zero full-state
intersection with each other, the original panel, the frozen indexed bank
or the complete-family bundle. The independent panel also has zero
intersection with the frozen Global universe. These statements cover the
listed snapshots. Other workers' unmaterialized methods are outside this
comparison.

The Global screen took 281.01 s, 165.82 s and 70.49 s in serial process
wall time for its three rounds. Each includes startup, normalization and
native/physical replay. Lean checking took 15.27 s. Measured regeneration,
frozen-panel reconstruction and the shared final audit took 0.11 s,
1.03 s and 0.83 s respectively. Including the initial 0.95 s frozen
manifest reconstruction gives a stage-time sum of 535.51 s for 492 fresh
keys, about 0.92 keys/s. This sum excludes manual coordination and file-copy
overhead. The independent screen took 21.28 s and its Lean check 4.62 s.
Neither yield is a global throughput estimate.

`round47_hits.tsv` contains the original panel's 64 indexed receipts.
Luna's `[108,4133]` witness was transported to the exact indexed state and
checked in `Round48Gaps.lean`. It is already the full-state Global residual
key `64a3558d4d4e6d2b20aa21dfd0bb4f57239e37fa07f117641ce4d10dbdbb6bb8`.
It adds one indexed local receipt and zero states to the union with the
492-key panel.

## Reproduction

From the repository root, with the Lean toolchain and solver binary built

```sh
python3 -B upper/construct23/residual23/panel.py
python3 -B upper/construct23/residual23/fresh/freeze.py
python3 -B upper/construct23/residual23/finalize.py
python3 -B upper/construct23/residual23/luna_import.py
python3 -B upper/construct23/residual23/check_controls.py
```

To rerun the direct screen, supply the existing pruning-table directory and
use a fresh output path. The solver is positive-only.

```sh
python3 -B upper/construct23/residual23/direct.py /tmp/new-screen.tsv --tables /path/to/tables --ms 3000 --targets upper/construct23/residual23/independent/targets.tsv
```

Check the saved fresh Lean certificate from `lean/` using
`lake env lean -j1 ../upper/construct23/residual23/fresh/Certificates.lean`.
The generator `certify.py` replays the words before comparing or writing
the Lean source.

## Checkerboard prototypes

The shallow exact search tried U≤2 A≤3 B H on both sides and found no
witnesses among the original 64. The later bounded U≤13, H x H beam used
centre-pair projections for ranking and full-state joins with charged
word costs. Width 128 found 0/64 on either side. Setup took about 5.6 s
per side. It fixes the solved frame, whereas the direct baseline permits
all free frames. It therefore gives a conservative, unequal-scope negative
test, not an exclusion. The 16 planted H x H controls on each side pass
physical replay. No further beam search on the original panel is justified
by this pilot.

`beam.cpp` and `interrupted.cpp` use the binary from `model_binary.py`.
Compile with `c++ -std=c++17 -O3`. The stored beam logs record the
per-target expansions and exact join counts. No GPU was used.

## Subsequent indexed receipts

Rounds 49–51 transport eight independently supplied Luna words to their
indexed representatives. All pass native, geometric and Lean checks.
The full-state audit in `../body_pilot/round-audit.json` shows that rounds
49 and 51 overlap the frozen Global residuals. One of the six round-50
receipts is in the frozen Global universe, leaving five additional states
against the pinned inventories. None overlaps the completed body 6576.
The source hashes and transported words are retained in the corresponding
`luna*-record.json` files and `round*_hits.tsv` files.
