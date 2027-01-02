# Frozen target-region ingest

This CPU pilot joins packed checkerboard block roots to Global Search's frozen
32-edge × 256-centre-pair × 11,520-corner region. The bundle is under
`results/family-wave/region-ingest-v1`. The region manifest authenticates its
four coordinate/provenance files and the bundle authenticates the receipts.

Run from this directory with a C++17 compiler and Python 3.

```sh
python3 -B family_wave_region_ingest_bench.py \
  results/family-wave/region-ingest-v1 /tmp/fto-region-new-run
```

The output directory must be new. The runner exports compact inputs, builds
the native query, scans both disjoint half-panels and the whole panel, checks
repeat and union equality, replays each hit in both models, and independently
enumerates two planted controls. The controls are legal positions generated
from the source roots. They exercise both direct and paired continuations.
The exhaustive control is deliberately slow and runs only on two roots.

## Query and evidence

The source includes 29,988 packed roots and their paired entry alignments.
For each of 576 puzzle symmetries, the query transports the checkerboard side
and first filters by the 12 edge sites. It then projects the inverse action
onto the 36-site body. A full state is reconstructed only on a body match.
The native query considers side actions of depth at most 11. Direct tails
through 10 and paired tails at 11 are reconstructed and independently replayed
within 23 turns. A replay failure aborts the run. Every retained witness
includes its body and corner indices, scramble, and source coordinates.

The seen and proven masks use Global's body-major layout of 1,440 bytes per
body, with little-endian corner bits. This positive-only ingest marks the same
bits in both masks. Unset bits remain unresolved. No ownership index or global
census is created here.

## Measured result

Run 3 found 194 edge matches and performed 2,234,880 eligible core tests. Both
16-edge halves had zero hits, as did the whole panel and its repeat. All
16 planted targets were recovered. The 41 control witnesses passed both
models, including 8 paired tails. Two independent full-action enumerations
agreed with the native output. See `run-3` for timings and logs.

Export took 3.72 s, the whole native scan 0.68 s, and verification 2.97 s
including setup and planted controls. The complete benchmark took 13.84 s
including compilation, repeated scans and exhaustive controls. These are
local CPU measurements with zero new independent-region hits. They do not
estimate a GPU speedup, dense-hit verification cost or global coverage. No
new global proof credit follows from this panel.
