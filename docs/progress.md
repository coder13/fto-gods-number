# Progress Ledger

Last updated: 2026-05-19.

## Strongest Verified Result

```text
lower_bound_gpu_beam_3050_20260505_183244_top01_lower21
proved no solution through depth 20
verified lower bound >= 21
nodes searched: 31,500,033,706,264
time: 177,026,470 ms, about 49.2h wall on RTX 3050
proof: data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl
case: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
gpu suffix mode: --gpu-legacy-heuristic, heuristic stack edge,bridge
gpu IDA nodes: 12,435,317,288,732
gpu IDA node share: 39.4772%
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
- The 3050 verifier probe default is now GPU recursive depth 12, which pushes
  essentially all suffix work into CUDA and avoids expensive CPU split
  generation on the current top-candidate lower-bound cases.
- GPU-recursive verifier batches now reuse CUDA input/result buffers instead of
  allocating device memory for every batch.
- GPU-recursive suffix inputs now carry precomputed edge and center-bridge
  ranks from the prefix/split generator, avoiding repeated rank work before
  every CUDA batch.
- GPU-recursive split generation now carries ranked child states through move
  ordering, avoiding duplicate child construction and reducing the remaining
  CPU-side overhead when a proof depth still needs split leaves.
- Active-depth verifier checkpoint cadence now auto-scales from GPU batch size
  and split depth, so resumability no longer forces tiny CUDA batches by
  default. Use `--checkpoint-survivors N` to trade throughput for finer restart
  granularity.
- Active-depth verifier work now appends a branch ledger JSONL beside proof
  reports. Each row records a completed survivor-prefix range with active
  depth, prefix depth, cumulative nodes, chunk nodes, and GPU totals.
- CUDA recursive suffix depth now supports up to 14. The default remains 12 on
  the 3050 because depth 14 was slower on lower18, but depth 14 is available
  for lower-21/target-depth-20 experiments where it cuts CPU split plies.
- GPU-recursive suffix search now supports full projection heuristic parity
  with the CPU verifier: edge, vertex, center orbit, center pair, and center
  bridge projections can all be evaluated in the CUDA suffix kernel. The old
  edge-plus-bridge GPU behavior remains available with
  `--gpu-legacy-heuristic`.
- The CUDA suffix kernel now performs on-the-fly child compatibility pruning:
  before pushing a child onto the GPU DFS stack, it recomputes the enabled
  projection heuristic and skips the child if it cannot fit in the remaining
  depth. Proof rows, metrics, benchmark output, and the web monitor expose
  `gpu_child_evaluated`, `gpu_child_pruned`, `gpu_child_prune_percent`, and
  `gpu_heuristic_stack`.
- GPU child compatibility pruning can now be thresholded with
  `--gpu-child-prune-max-remaining N` for experiments. The threshold is reported
  in startup logs, proof rows, and benchmark headers. This lets us test whether
  full projection scoring only near leaves can win back wall time.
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
- The `lower_bound_gpu_beam_3050_20260505_183244_top01_lower21` verification
  completed successfully on 2026-05-19. It proved no solution through depth 20,
  searched 31,500,033,706,264 nodes, and certified lower bound >= 21. This is
  now the strongest durable result in the repository.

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
Wall time and CPU/GPU split are the useful signals here. Depth 10 was much
better than depth 8 for these proof probes.

2026-05-14 verifier optimization benchmarks on RTX 3050:

```text
lower17 baseline before this optimization pass, gpu recursive depth 10:
  artifact: data/benchmarks/verifier_baseline_lower17_20260514.jsonl
  wall_ms: 133,218
  case_time_ms: 120,414
  nodes: 591,879,028
  gpu_ida_node_percent: 99.4921
  gpu_ida_batches: 463

lower17 after workspace reuse, automatic checkpoint cadence, known prefix h,
precomputed edge/bridge ranks, and split-generator cleanup, gpu recursive
depth 12:
  artifact: data/benchmarks/verifier_split_cleanup_rd12_lower17_20260514.jsonl
  wall_ms: 24,365
  case_time_ms: 11,869
  nodes: 624,871,743
  gpu_ida_node_percent: 100.0
  gpu_ida_batches: 5

lower17 split-heavy comparison, same optimized binary but gpu recursive depth
10:
  artifact: data/benchmarks/verifier_split_cleanup_rd10_lower17_20260514.jsonl
  wall_ms: 45,749
  case_time_ms: 33,380
  nodes: 622,795,151
  gpu_ida_node_percent: 99.9304
  gpu_ida_batches: 27

lower18 after the same changes, gpu recursive depth 12:
  artifact: data/benchmarks/verifier_split_cleanup_rd12_lower18_20260514.jsonl
  wall_ms: 132,390
  case_time_ms: 119,921
  nodes: 10,221,032,851
  gpu_ida_node_percent: 100.0
  gpu_ida_batches: 7

lower18 comparison point, old gpu recursive depth 10:
  artifact: data/benchmarks/comm_prune_lower18_rd10_gpu-recursive_iter01.proof.jsonl
  wall_ms: 585,892
  case_time_ms: 572,315
  nodes: 10,195,509,411
  gpu_ida_node_percent: 99.9356
```

Interpretation: the lower17 target moved from about 133s wall to about 24s wall
on the same 3050, and the lower18 target moved from about 586s wall to about
132s wall. The split-heavy depth-10 lower17 run also improved from about 60s to
about 46s after rank-carrying split generation. Depth 12 is the current best
default for these cases.

2026-05-15 depth-14 and branch-ledger checks on RTX 3050:

```text
lower17 with depth-14-capable binary, gpu recursive depth 12:
  artifact: data/benchmarks/verifier_depth14_rd12_lower17_20260515.jsonl
  wall_ms: 24,741
  case_time_ms: 12,115
  gpu_ida_node_percent: 100.0

lower17 with gpu recursive depth 14:
  artifact: data/benchmarks/verifier_depth14_rd14_lower17_20260515.jsonl
  wall_ms: 24,499
  case_time_ms: 12,026
  gpu_ida_node_percent: 100.0

lower18 with gpu recursive depth 14:
  artifact: data/benchmarks/verifier_depth14_rd14_lower18_20260515.jsonl
  wall_ms: 146,831
  case_time_ms: 134,252
  gpu_ida_node_percent: 100.0

branch-ledger smoke, lower17 with checkpoint survivors 8192:
  artifact: data/benchmarks/verifier_branch_ledger_lower17_20260515.jsonl
  ledger: data/benchmarks/verifier_branch_ledger_lower17_20260515_gpu-recursive_iter01.proof.jsonl.branches.jsonl
```

Interpretation: depth 14 is safe and available, but not a new global default.
The branch ledger emitted completed survivor chunks correctly; the smaller
checkpoint interval slowed the lower17 run, as expected, because it forced many
small GPU batches.

2026-05-19 lower22-shaped bounded verifier benchmarks on RTX 3050:

```text
case: lower_bound_gpu_beam_3050_20260505_183244_top01_lower22
bounded active survivors: 4 of 449,280 at prefix depth 5
start depth: 21
assume no solution through: 20

legacy, prefix 5, recursive 12, checkpoint every survivor:
  artifact: data/benchmarks/bounded_lower22_p5_d12_4surv_legacy.jsonl
  wall_ms: 68,222
  case_time_ms: 55,739
  nodes: 2,538,984,981
  nodes_per_wall_second: 37,216,513

legacy, prefix 5, recursive 12, automatic checkpoint cadence:
  artifact: data/benchmarks/bounded_lower22_p5_d12_4surv_legacy_auto_ckpt.jsonl
  wall_ms: 64,194
  case_time_ms: 51,706
  nodes: 2,538,984,981
  nodes_per_wall_second: 39,552,984

full projection + child pruning, prefix 5, recursive 12:
  artifact: data/benchmarks/bounded_lower22_p5_d12_4surv_fullproj.jsonl
  wall_ms: 77,954
  case_time_ms: 65,468
  nodes: 196,208,653
  gpu_child_prune_percent: 92.2767

full projection, child pruning disabled, prefix 5, recursive 12:
  artifact: data/benchmarks/bounded_lower22_p5_d12_4surv_fullproj_nochild.jsonl
  wall_ms: 84,047
  case_time_ms: 70,932
  nodes: 2,538,982,751

full projection child pruning only for remaining <= 6:
  artifact: data/benchmarks/bounded_lower22_p5_d12_4surv_prune6.jsonl
  wall_ms: 91,633
  case_time_ms: 78,693
  nodes: 2,497,410,606

legacy, prefix 5, recursive 10:
  artifact: data/benchmarks/bounded_lower22_p5_d10_4surv_legacy.jsonl
  wall_ms: 115,369
  case_time_ms: 102,921
  gpu_ida_batches: 48
```

Interpretation: the production lower22 verifier should stay on legacy GPU
suffix mode with prefix depth 5, recursive depth 12, recursive batch 262144,
and automatic checkpoint cadence. Full projection pruning dramatically reduces
counted nodes, but the extra projection work per child is slower on the 3050.
Do not use `--checkpoint-survivors 1` for production; keep it for resume smoke
tests.

## Documentation And Strategy

- Orbit-based practical strategy captured in
  `docs/orbit-based-strategy.md`, including distance-vector scoring, conflict
  metrics, stabilizer macro mining, fibers, phase solvers, projection MITM
  filters, and orbit-aware symmetry rules.
- End-to-end app architecture and improvement handoff captured in
  `docs/app-handoff-report.md` for use as a compact prompt/context file for
  deeper optimization reasoning.

## In Progress

- Preparing lower-bound-22 work from the certified lower21 candidate. The next
  proof target would need to prove no solution through depth 21 for the same
  candidate, with `--start-depth 21 --assume-no-solution-through 20`.
- Using the web monitor to watch the candidate-search -> probe -> certified-LB
  pipeline, including chunk timing, eval/sec, GPU batch timing, best heuristic
  fields, orbit conflict fields, macro usage, proof milestones, and the next
  ntfy proof threshold.
- Comparing macro-enabled and macro-free chunks to see whether controlled
  edge-neutral moves improve center/bridge/conflict fields or proof survival.
- Continuing verifier throughput work around projection MITM filters,
  symmetry/canonical state transforms, and stronger center/bridge projections
  for deep probes.
- Preserving and checksumming the lower21 proof, branch ledger, checkpoint, case
  file, edge PDB, and 8 center-bridge PDBs before launching any lower22 run.

## Blocked Or Not Started

- Verification of a known 21-move edge-only hard state.
- Verification of a known 23-move regular FTO state.
- Search for a proved 24-move regular FTO state.
- Full regular center PDB storage or disk/cluster generation.
- Symmetry-reduced coset/bucket proof for a global upper bound.
