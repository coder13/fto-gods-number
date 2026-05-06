# Progress Ledger

Last updated: 2026-05-06.

## Strongest Verified Result

```text
candidate_10519963
proved no solution through depth 16
verified lower bound >= 17
nodes searched: 1,147,274,559
time: about 5.0 hours
proof: data/proofs/parallel_3050_bridge8_20260505_top01_lower17.jsonl
case: tests/cases/parallel_3050_bridge8_20260505_top01_lower17.txt
```

## Completed Foundations

- C++17/CUDA project scaffold with core library, tools, tests, and data layout.
- Full FTO geometric move engine for the 16 regular face turns.
- Regular-center state model with identical same-colored centers.
- Edge even-permutation rank/unrank for 239,500,800 states.
- Vertex raw/canonical ranking; canonical count is 960.
- Regular center orbit ranking; two 369,600-state orbits.
- In-memory vertex, center orbit, and center-pair PDBs.
- CPU and CUDA edge PDB generation with checkpoint/resume.
- Edge PDB byte/nibble storage, metadata, checksums, validation, and stats.
- Batch case verifier with text/JSONL proof reports.
- Candidate finder with text/JSONL reports and case extraction.
- Handoff manifest verification for PDBs, checkpoints, candidates, proofs, and
  case files.
- Read-only web monitor with lazy loading and chunk browser.

## Generated Table Milestones

```text
data/edge_d7.pdb
checksum: 0x9605ad27045ea83e
visited: 4,819,791

data/edge_d8.pdb
checksum: 0x169d70574742f26d
visited: 26,252,800

data/edge_d9.pdb
checksum: 0x11c29835c7128d79
visited: 102,662,922

data/edge_full_3050.pdb
checksum: 0x3c52bc8c32e0c5c1
visited: 239,500,800
max edge distance: 13
deepest edge frontier size: 366
```

All 8 center-bridge projection tables have been generated on the RTX 3050 under
`data/bridges/`, are depth 9, CUDA-generated, validated, and manifest-clean.

## Candidate Search Progress

- Center-bridge projections are loaded as a stack and combined with `max(...)`.
- Candidate reports include bridge ranks, distances, and bridge pressure.
- Diversity modes include edge, center, bridge, edge-center, edge-bridge, and
  center-bridge.
- GPU scoring supports random batches, hill-climb neighbor batches, rank-walk,
  and rank-beam.
- Current preferred long-run mode is `gpu-rank-beam` with all 8 bridge PDBs.
- Probe tooling now skips reusable existing proofs only when the scramble
  matches the current candidate.
- Probe threshold gates can require minimum heuristic, edge, bridge, bridge
  pressure, center, and center-pair scores.

## Recent GPU Optimizations

- Persistent CUDA rank-mutation worker for CPU/GPU overlap.
- Fused edge plus center-bridge rank mutation scoring.
- Device workspace reuse for repeated rank mutation batches.
- GPU prefiltering for large beam batches.
- Progress logs with GPU submit/done timing.
- Unique beam expansion to avoid repeated one-move children.
- Two-ply beam expansion via `--beam-expand-depth 2`, now default in the
  lower-bound campaign wrapper.

## In Progress

- Running longer 3050 lower-bound campaigns to find candidates that may prove
  no solution through depth 17, giving lower bound at least 18.
- Using the web monitor to watch chunk timing, eval/sec, GPU batch timing,
  best heuristic fields, and proof milestones.

## Blocked Or Not Started

- Verification of a known 21-move edge-only hard state.
- Verification of a known 23-move regular FTO state.
- Search for a proved 24-move regular FTO state.
- Full regular center PDB storage or disk/cluster generation.
- Symmetry-reduced coset/bucket proof for a global upper bound.
