# Progress Ledger

Last updated: 2026-05-11.

## Strongest Verified Result

```text
lower_bound_gpu_beam_3050_20260505_183244_top01_lower18
proved no solution through depth 17
verified lower bound >= 18
nodes searched: 10,195,509,411
time: about 9.8 minutes wall on RTX 3050
proof: data/benchmarks/comm_prune_lower18_rd10_gpu-recursive_iter01.proof.jsonl
case: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower18.txt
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
- Read-only web monitor with lazy loading, campaign summary, progress story,
  and chunk browser.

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
- Orbit conflict candidate scoring behind `--orbit-conflict-scoring`, including
  per-center-orbit distances, escape-move counts, best-child heuristic, and
  conflict telemetry in reports, progress logs, analyzer output, and web
  monitor chunk views.
- Probe tooling can optionally gate on `-MinOrbitConflictScore` and
  `-MaxOrbitEscapeMoves` once enough conflict-scored chunks exist.
- Standalone edge-neutral stabilizer macro miner added as
  `fto_mine_stabilizers`, with JSONL/text output, bounded per-edge pairing, and
  a CTest smoke.
- Candidate search can now load mined macro JSONL files with `--macro-file` and
  use them via `--macro-mutation-rate` in hill-climb and GPU rank-beam modes,
  reporting `macro_applied`, `macro_length`, and macro usage counters.
- IDA*/verifier search now canonicalizes adjacent commuting opposite-face
  moves (`R/BL`, `L/BR`, `U/D`, `F/B`) by preserving one face-ordering. This is
  enabled by default and can be disabled with `--no-commutation-pruning`.
- The 3050 verifier probe default is now GPU recursive depth 10, which pushes
  nearly all suffix work into CUDA on the current top-candidate lower-bound
  cases.
- Deep verifier runs can now resume from a previously proven lower-depth
  artifact with `--start-depth N --assume-no-solution-through N-1`, avoiding
  repeated depth-18 work when probing the same scramble for lower bound 20/21.
- `fto_verify_cases` now writes resumable verifier checkpoints beside proof
  reports by default. With `--proof-out data\proofs\case.jsonl`, the sidecar is
  `data\proofs\case.jsonl.checkpoint.jsonl`. Each checkpoint is updated after a
  complete no-solution depth finishes. GPU-recursive verification also updates
  the checkpoint after deterministic survivor-prefix chunks inside the active
  depth, recording the completed survivor count and active-depth node count.
  Active-depth resume is guarded by prefix depth and survivor count so changed
  verifier knobs do not reuse incompatible branch progress.

## Verifier Benchmark Baselines

2026-05-07 smoke verifier benchmark:

```text
artifact: data/benchmarks/verify_benchmark_smoke_20260506.jsonl
started: 2026-05-06T21:47:44-07:00
case file: tests/cases/shallow_cases.txt
edge PDB: data/edge_full_3050.pdb
center bridge PDBs: all 8
iterations: 1

cpu:
  passed: 4/4
  wall_ms: 6881
  case_time_ms: 0
  nodes: 14
  nodes_per_wall_second: 2.03
  max_depth: 3
  max_initial_h: 3

gpu-recursive:
  passed: 4/4
  wall_ms: 13114
  case_time_ms: 26
  nodes: 24
  nodes_per_wall_second: 1.83
  nodes_per_case_second: 923.08
  gpu_prefix_score_ms: 5
  gpu_ida_ms: 21
  gpu_ida_nodes: 19
  gpu_ida_leaves: 1
  gpu_ida_batches: 1
  gpu_ida_fallback_depths: 0
```

Interpretation: this is a harness and GPU-path sanity benchmark, not a deep
verifier performance benchmark. Use the lower-bound case benchmark commands in
`docs/workflows.md` for real before/after throughput comparisons.

2026-05-11 lower-bound verifier benchmarks on RTX 3050:

```text
commutation A/B, case lower_bound_gpu_beam_3050_20260505_183244_top01_lower16
  pruning off, gpu recursive depth 8:
    wall_ms: 64808
    case_time_ms: 50826
    nodes: 41,018,085
    gpu_prefixes: 614,656
  pruning on, gpu recursive depth 8:
    wall_ms: 49859
    case_time_ms: 34705
    nodes: 24,170,522
    gpu_prefixes: 449,280

recursive-depth tuning with commutation pruning:
  lower16 target, gpu recursive depth 10:
    wall_ms: 20644
    case_time_ms: 7434
    nodes: 34,978,909
    gpu_ida_node_percent: 100.0
  lower17 target, gpu recursive depth 10:
    wall_ms: 58209
    case_time_ms: 44990
    nodes: 622,795,151
    gpu_ida_node_percent: 99.9304
    proved_no_solution_through: 16
  lower18 target, gpu recursive depth 10:
    wall_ms: 585892
    case_time_ms: 572315
    nodes: 10,195,509,411
    gpu_ida_node_percent: 99.9356
    proved_no_solution_through: 17
```

Interpretation: node counts are not directly comparable between recursive
depth 8 and 10 because deeper GPU suffix search counts more internal GPU nodes.
Wall time and CPU/GPU split are the useful signals here. Depth 10 is much
better for the current 3050 proof probes.

## Documentation And Strategy

- Orbit-based practical strategy captured in
  `docs/orbit-based-strategy.md`, including distance-vector scoring, conflict
  metrics, stabilizer macro mining, fibers, phase solvers, projection MITM
  filters, and orbit-aware symmetry rules.

## In Progress

- Running longer 3050 lower-bound campaigns to find candidates that can climb
  from the current depth-16 proof frontier toward depth 21, giving a verified
  lower bound of at least 22.
- Using the web monitor to watch the candidate-search -> probe -> certified-LB
  pipeline, including chunk timing, eval/sec, GPU batch timing, best heuristic
  fields, orbit conflict fields, macro usage, proof milestones, and the next
  ntfy proof threshold.
- Comparing macro-enabled and macro-free chunks to see whether controlled
  edge-neutral moves improve center/bridge/conflict fields or proof survival.
- Continuing verifier throughput work around projection MITM filters,
  symmetry/canonical state transforms, and stronger center/bridge projections
  for deep probes.
- A direct depth-18 rerun for the newer `top01_lower21` candidate did not
  finish within a 20-minute benchmark window, so proving lower bound 21 on this
  candidate still needs either a much longer resumed verifier run or stronger
  pruning/candidate quality.

## Blocked Or Not Started

- Verification of a known 21-move edge-only hard state.
- Verification of a known 23-move regular FTO state.
- Search for a proved 24-move regular FTO state.
- Full regular center PDB storage or disk/cluster generation.
- Symmetry-reduced coset/bucket proof for a global upper bound.
