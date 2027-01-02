# FTO Solver App Handoff Report

Last updated: 2026-05-19.

This report is written for a future AI agent or engineer that needs a complete
mental model of this repository before proposing major improvements. It
describes how the app works today, what it proves, how data flows through the
tools, where CUDA is used, what artifacts are trustworthy, and where the next
optimization leverage probably lives.

## One-Sentence Summary

This repository is a C++17/CUDA workbench for regular Face-Turning Octahedron
lower-bound research: it generates projection pattern databases, searches for
hard candidate states, verifies individual candidates with exact IDA* proofs,
writes resumable proof artifacts, and exposes long-run progress through a
read-only local web monitor.

It is not yet a global God's-number proof system.

## What The App Is Trying To Do

The immediate goal is to find and certify individual FTO states that require
many moves. The verifier proves statements of this form:

```text
for candidate X, no solution exists through depth d
therefore distance(X) >= d + 1
```

The current strongest durable result recorded in project docs is:

```text
case: lower_bound_gpu_beam_3050_20260505_183244_top01_lower21
proved no solution through depth 20
therefore verified lower bound >= 21
nodes searched: 31,500,033,706,264
proof time: 177,026,470 ms, about 49.2h on RTX 3050
proof: data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl
case: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
```

That is an individual-candidate lower bound, not a global upper-bound proof.
The proof row has `status=ok`, `found=false`, and
`proved_no_solution_through=20`.

The long-term goal is broader: build enough solver, projection, artifact, and
proof machinery to eventually support a bucket/coset-style proof for all FTO
states. That global proof layer does not exist yet.

## Core Correctness Rules

These rules are non-negotiable:

```text
regular FTO centers are identical by color
projection distances are admissible lower bounds
heuristics combine with max(...), not sum(...)
candidate-search scores are not verifier pruning rules
partial checkpoints are not proofs
GPU and CPU verifier paths must obey exactly the same move/pruning rules
```

The key heuristic rule is:

```text
h(state) = max(
    edge_pdb,
    vertex_pdb,
    center_orbit_pdbs,
    center_pair_pdbs,
    center_bridge_pdbs
)
```

Summing those fields is unsafe unless a future cost-partitioning proof is added,
because one real FTO move can improve several projections at once.

## State Model

The regular FTO state is represented in C++ as:

```cpp
struct FtoState {
    std::array<uint8_t, kNumVertices> vertex_perm;
    std::array<uint8_t, kNumVertices> vertex_ori;
    std::array<uint8_t, kNumEdges> edge_perm;
    std::array<uint8_t, kNumCenters> center_color;
};
```

The implemented move set is the 16 regular face turns:

```text
R L U D F B BR BL
R' L' U' D' F' B' BR' BL'
```

Each face turn is a 120-degree turn. The move tables are generated from the
geometry in `native/src/move.cpp` and then used as compact table lookups.

Important invariants:

```text
move^3 = identity
move followed by inverse = identity
scramble followed by inverse scramble = solved
regular center rank/unrank treats same-colored centers as identical
```

## Coordinate Model

The scalable solver uses ranked coordinates rather than full sticker strings.
The important coordinates are:

| Coordinate | Count | Current role |
| --- | ---: | --- |
| Vertex canonical coordinate | 960 | Tiny PDB, tests, heuristic |
| Edge even permutation | 239,500,800 | Main disk PDB and candidate driver |
| Center orbit C0 | 369,600 | Exact in-memory PDB |
| Center orbit C1 | 369,600 | Exact in-memory PDB |
| Center pair projection | 48,400 each | 16 exact in-memory projections |
| Center bridge projection | 369,600 * 220 | Disk PDB stack under `data/bridges` |

The full regular FTO state count factors as:

```text
960 * 239,500,800 * 369,600^2
= 31,408,133,379,194,880,000,000
```

The full center coordinate is too large for a simple local table:

```text
369,600^2 = 136,604,160,000 center states
```

That is why the app currently uses smaller center projections instead of a full
two-center-orbit PDB.

## Core Library Map

The reusable C++ library target is `fto_core`. It is built from:

```text
native/src/move.cpp
    geometric move-table generation and FtoState move application

native/src/rank.cpp
    edge rank/unrank, vertex rank/unrank, center orbit rank/unrank

native/src/pdb.cpp
    CPU edge PDB generation, storage, validation, metadata, checkpoints

native/src/pdb_cuda.cu
    CUDA edge PDB frontier expansion

native/src/center_bridge.cpp
    center-bridge projection ranking, CPU PDB generation, metadata

native/src/center_bridge_cuda.cu
    CUDA center-bridge PDB generation

native/src/ida.cpp
    in-memory vertex/center/center-pair PDBs, admissible heuristic, CPU IDA*

native/src/candidate_score_cuda.cu
    CUDA candidate scoring, rank mutation, and bounded verifier suffix search

native/src/alg.cpp
    move sequence parsing and formatting helpers
```

Header entry points live under `native/include/fto/`.

## Executable Map

The CMake build creates these tools:

```text
fto_tool
    general CLI: info, solve, edge PDB generation, CUDA info, PDB summaries

fto_find_candidates
    random, hill-climb, rank-walk, and GPU beam candidate search

fto_extract_cases
    converts candidate JSONL reports into verifier case files

fto_verify_cases
    exact verifier for case files, with text/JSONL proof output

fto_benchmark_candidates
    candidate-scoring benchmarks

fto_center_bridge_pdb
    center-bridge PDB generator

fto_mine_stabilizers
    mines edge-neutral stabilizer macros for candidate search

fto_handoff_manifest
    produces and verifies checksummed artifact manifests

fto_tests
    invariant and smoke test suite
```

## Pattern Databases

The app currently has these PDB layers:

```text
vertex PDB
    tiny, in memory

single center-orbit PDBs
    two 369,600-entry exact byte tables, in memory

center-pair PDBs
    16 exact 48,400-entry byte tables, in memory

edge PDB
    disk table, conventional path data/edge_full_3050.pdb
    full byte table has 239,500,800 entries

center-bridge PDBs
    disk tables under data/bridges/
    current standard set has 8 tables
```

The edge PDB supports byte and nibble storage. Byte format is required for full
tables because edge distances can exceed 15. Nibble format is only safe for
shallow/debug tables.

Generated tables should have metadata sidecars with:

```text
command
format
visited count
completed depth
engine, CPU or CUDA
CUDA device, if relevant
checksum
validation status
```

## Candidate Search

Candidate search is not proof. Its job is to find states worth spending verifier
time on.

The main executable is:

```text
build/fto_find_candidates.exe
```

Main modes:

```text
random
hill-climb
gpu-rank-walk
gpu-rank-beam
edge-frontier
center-bridge-frontier
```

The current production preference is `gpu-rank-beam`. It keeps many active
rank walks alive, expands each walk, asks CUDA to mutate and score edge plus
center-bridge ranks in large batches, materializes full states only for a
smaller survivor set, CPU-scores the tiny projections, and keeps the strongest
walks for the next step.

Important candidate fields:

```text
h
edge_h
vertex_h
center_h
center0_h
center1_h
center_pair_h
center_bridge_h
center_bridge_pressure
center_bridge_distances
orbit_conflict_score
orbit_best_child_h
orbit_escape_moves
macro_applied
macro_length
```

`h` is admissible. Many other fields are search tie-breakers. They help choose
interesting states, but they must never become verifier pruning unless proven
admissible.

### GPU Candidate Path

The CUDA candidate scorer is implemented in `native/src/candidate_score_cuda.cu` and
exposed through `CandidateGpuScorer` in `native/include/fto/candidate_score.h`.

It can:

```text
score edge and bridge ranks in a batch
apply one-move edge-rank mutations
apply one-move center-bridge-rank mutations
apply fused edge plus bridge rank mutations
run the bounded GPU IDA suffix kernel used by the verifier
```

`CandidateGpuRankMutationWorker` keeps a persistent worker thread around the
CUDA scorer so CPU work can overlap with an in-flight GPU mutation batch.

Useful candidate search knobs:

```text
--gpu-score-batch N
--gpu-target-batch N
--gpu-prefilter-factor N
--active-walks N
--neighbors-per-step N
--beam-unique-moves
--beam-expand-depth 1|2|3
--orbit-conflict-scoring
--macro-file path
--macro-mutation-rate 0..100
--progress-log path
--gpu-progress
```

`--beam-expand-depth 2` is important because one-ply append has only about 14
useful legal children after move pruning. A deeper unique beam gives each
parent up to roughly 196 useful two-ply children instead of repeatedly asking
for duplicate one-move children.

## Stabilizer Macro Mining

The tool `fto_mine_stabilizers` searches for short sequences that leave one
projection unchanged while moving others. The implemented useful case is
edge-neutral macros.

The method:

```text
generate reduced sequences up to a depth
group by edge effect
when two sequences have the same edge effect, compose one with the inverse of the other
the resulting macro has net identity effect on edges
score the macro by what it does to centers and vertices
emit JSONL
```

Candidate search can load those macros with `--macro-file` and occasionally use
them as mutation operators with `--macro-mutation-rate`.

Macros are useful for finding hard states. They are not verifier pruning rules.

## Case Extraction

Candidate reports can be converted into verifier cases with:

```text
build/fto_extract_cases.exe
```

Case files are pipe-delimited:

```text
name|max_depth|expect_depth|expect_no_solution_through|scramble
```

Each row must provide exactly one expectation:

```text
expect_depth
    verifier should find an optimal solution of exactly this depth

expect_no_solution_through
    verifier should prove no solution through this depth
```

For lower-bound work, the second form is the important one.

## Exact Verifier

The exact verifier is:

```text
build/fto_verify_cases.exe
```

Its job is to prove one or more case-file rows. It uses IDA*:

```text
for depth = start_depth..max_depth:
    search all legal paths within depth
    prune when admissible heuristic > remaining depth
    if solved, report optimal solution
    if exhausted with no solution, depth is proved impossible
```

If a lower-bound case proves no solution through depth `d`, the certified lower
bound is `d + 1`.

### Default PDB Loading

The verifier now auto-loads conventional local tables when present:

```text
data/edge_full_3050.pdb
data/bridges/center_bridge_*.pdb
```

Use explicit `--edge-pdb`, repeated `--center-bridge-pdb`, or
`--no-default-pdbs` when a run needs nonstandard tables or a shallow CPU-only
test.

### CPU Verifier Responsibilities

The CPU owns:

```text
case parsing
PDB loading
depth iteration
prefix generation
move ordering
proof bookkeeping
checkpoint/resume validation
JSONL proof rows
metrics rows
branch ledger rows
```

### GPU Verifier Responsibilities

The GPU owns bulk fixed-shape work:

```text
score shallow prefix batches against edge and bridge PDBs
reject prefixes whose admissible score already exceeds remaining depth
expand selected survivor prefixes for a bounded suffix depth
return found/no-found, exact node counts, and timing counters
```

This is intentionally not a naive fully recursive GPU search. The irregular
tree control and proof accounting stay on CPU. CUDA gets fixed-depth packed
suffix batches.

### Current Production Verifier Shape

The current 3050 default for serious probes is:

```text
--gpu-prefix-depth 5
--gpu-prefix-batch 262144
--gpu-recursive-ida
--gpu-recursive-depth 12
--gpu-recursive-batch 262144
```

Depth 14 is compiled and available, but depth 12 is still the default because
benchmarks showed depth 14 was not globally faster on the known lower18 shape.

For repeated deeper work on the same candidate, the verifier can skip already
proved lower depths:

```text
--start-depth N
--assume-no-solution-through N-1
```

Example: if no solution through 19 is already known, a depth-20 attempt can run
with `--start-depth 20 --assume-no-solution-through 19`.

### Verifier Startup Logs

The verifier prints immediate lifecycle lines to stderr:

```text
verifier_start
verifier_outputs
verifier_pdbs
verifier_gpu
verifier_case_start
verifier_case_done
verifier_done
```

This lets console users see that a deep run actually started, which PDBs and GPU
mode it loaded, and whether it resumed checkpointed work. These lines go to
stderr so JSONL proof output stays machine-readable.

## Checkpoints And Branch Ledgers

Deep verifier runs can last days, so resumability is built in.

When `--proof-out` is set, the verifier writes:

```text
proof.jsonl
proof.jsonl.checkpoint.jsonl
proof.jsonl.branches.jsonl
proof.jsonl.metrics.jsonl
```

The checkpoint records:

```text
case name
case line
max depth
completed_no_solution_through
active_depth
active_prefix_depth
completed_survivors
active_survivor_count
active_depth_nodes
nodes_by_depth
scramble
```

During GPU-recursive verification, active-depth checkpoints record progress
through deterministic survivor-prefix chunks. Resume is guarded by matching:

```text
scramble
case name and line
active prefix depth
survivor count
```

The branch ledger records completed survivor ranges. It is currently an audit
and progress artifact, while the compact checkpoint sidecar drives resume.

Important limitation: this is not yet a fully stable branch-ledger proof system.
Changing prefix depth or survivor generation can invalidate active-depth resume.
A future improvement should make branch IDs stable enough that batch size,
checkpoint interval, and worker count can change without losing completed work.

## Campaign Orchestration

Current release orchestration is facilitator-driven. The public worker app
claims verifier jobs from the facilitator, and operator-side candidate/probe
campaigns should use compiled tools or private local harnesses. Those
operator harnesses orchestrate:

```text
candidate-search chunks
candidate JSONL outputs
case extraction
optional chunk verification
periodic top-candidate probes
handoff manifest verification
ntfy.sh milestone alerts
master and per-chunk logs
```

Manual probes select top candidates from a run, apply optional gates, write
temporary case files, invoke `fto_verify_cases`, and can skip existing proofs
only when the proof scramble matches the candidate.

Probe gates are quality filters only:

```text
minimum initial h
minimum edge h
minimum bridge h
minimum bridge pressure
minimum center h
minimum center-pair h
minimum orbit conflict score
maximum orbit escape moves
```

They do not affect proof correctness because any candidate that reaches the
verifier is still checked by exact IDA*.

## Web Monitor

The local monitor is:

```text
python native/tools/fto_web_monitor.py --host 0.0.0.0 --port 8765
```

It is read-only. It does not start, stop, or modify solver jobs.

The backend is a small Python `ThreadingHTTPServer`. It scans:

```text
data/checkpoints/
data/*.pdb
data/bridges/*.pdb
data/candidates/*.jsonl
data/proofs/*.jsonl
data/logs/*
data/handoff_manifest.txt
current OS process list
```

Important API endpoints:

```text
/api/overview
/api/processes
/api/checkpoints
/api/pdbs
/api/reports
/api/proofs?limit=N&offset=N
/api/proof-summary
/api/candidate-runs
/api/chunks?run=name&limit=N&offset=N
/api/manifest
/api/logs?path=...&tail_bytes=N
```

The frontend is plain HTML/CSS/JS under `native/tools/web_monitor/`. It lazy-loads the
heavier views so initial stats render quickly. It displays the app as separate
stories:

```text
candidate search
probing
verification
PDB/checkpoint tables
chunk history
proof history
recent log tail
```

For active lower-bound proofs, the most meaningful fields are:

```text
certified lower bound
proved_no_solution_through
active depth
survivor branch progress
active-depth nodes
GPU node percentage
verifier rate
checkpoint update time
process runtime
```

Branch progress is useful, but it is not exact wall-time progress because some
survivor branches are much harder than others.

## Artifact Layout

Generated data belongs under `data/` and should stay out of git:

```text
data/*.pdb
data/*.pdb.meta.txt
data/bridges/*.pdb
data/bridges/*.pdb.meta.txt
data/checkpoints/
data/candidates/*.jsonl
data/proofs/*.jsonl
data/logs/*
data/benchmarks/*.jsonl
data/handoff_manifest.txt
```

Case files that name interesting proof targets live under:

```text
tests/cases/*.txt
```

The handoff manifest tool verifies checksums and metadata before artifacts are
copied to another machine:

```text
build/fto_handoff_manifest.exe --root . --verify --out data/handoff_manifest.txt
```

## Benchmarking

Verifier benchmarking should run `fto_verify_cases` directly with fixed inputs
and fixed GPU knobs. Compare profiles such as:

```text
cpu
gpu-prefix
gpu-recursive
```

Key metrics:

```text
wall_ms
case_time_ms
nodes
nodes_per_wall_second
gpu_ida_nodes
gpu_ida_ms
gpu_ida_node_percent
gpu_ida_batches
gpu_ida_queue_wait_ms
failed
```

Current important lesson: recursive-depth changes can change node accounting.
Compare wall time and completed proof work, not raw node count alone.

Known benchmark results from project docs:

```text
lower17:
    old-ish baseline around 133s wall
    optimized gpu-recursive depth 12 around 24s wall

lower18:
    old gpu-recursive depth 10 around 586s wall
    optimized gpu-recursive depth 12 around 132s wall

lower19 proof:
    completed proof through depth 18
    about 58h 41m wall
    253,256,652,759 nodes
```

## Tests

Core checks:

```text
native\make.bat
build/fto_tests.exe
ctest --test-dir build --output-on-failure
build/fto_handoff_manifest.exe --root . --verify --out data/handoff_manifest.txt
```

The test suite covers state/move invariants, rank/unrank, baby FTO facts,
PDB generation/validation, smoke verifier cases, candidate search smoke, macro
mining smoke, case extraction, and manifest verification.

Any serious verifier change should add or run differential tests where CPU and
GPU agree on shallow cases.

## Where The App Is Strong

The app already has:

```text
solid regular-center modeling
ranked coordinates for the main projections
full edge PDB
all standard center-bridge tables
exact IDA* verifier
GPU suffix expansion
resumable checkpoints
branch ledger audit rows
proof and candidate JSONL artifacts
web monitor visibility
benchmark harness
ntfy.sh milestone alerts
```

It is now far beyond raw random search. The candidate finder can evaluate huge
GPU batches, and the verifier can move most counted suffix nodes into CUDA on
known benchmark shapes.

## Where The App Is Still Weak

The main weaknesses are architectural, not just local speed issues:

```text
active-depth proof progress is still tied too tightly to one run configuration
branch ledger is not yet the primary proof/resume abstraction
hard-branch variance is not used for scheduling
GPU work can still starve if CPU prefix feeding is slow
projection stack may leave large pruning power unused
candidate quality and proof difficulty are not yet coupled by feedback
global bucket/coset proof machinery does not exist
```

The verifier is faster, but depth 20 and beyond still grow brutally. Stronger
pruning is likely more valuable than merely increasing nodes per second.

## Highest-Leverage Improvement Directions

### 1. Make A Stable Branch Ledger The Proof Primitive

For a case and target depth, generate a deterministic prefix frontier. Assign
each survivor prefix a stable branch ID. Proof progress should become:

```text
branch 0 complete: no solution
branch 1 complete: no solution
...
all branches complete: depth proved impossible
```

Then resume, batch size, worker count, and checkpoint cadence can vary without
discarding already completed branch IDs.

This also unlocks multiple workers or machines sharing proof work safely.

### 2. Add Full Proof Manifests

Final proof rows should capture:

```text
git commit
binary hash
move-table hash
regular-center model version
heuristic rule
canonicalization rule version
edge PDB hash
bridge PDB hashes
case hash
branch ledger hash
CUDA kernel/build identity
```

This makes a proof auditable months later.

### 3. Autotune Split Depths Per Case

Do not assume one GPU prefix depth and recursive depth are always best. For each
deep run, sample survivor prefixes under combinations such as:

```text
prefix depth: 4, 5, 6, 7
recursive depth: 10, 12, 14
batch size: 65536, 131072, 262144
```

Pick the configuration that minimizes predicted wall time for that candidate
and depth.

### 4. Persistent GPU Work Queue

Move toward:

```text
CPU generates branch chunks
CPU packs states for the next chunk
GPU expands current chunk
async writer records completed branch ranges
```

Use double buffering and make queue starvation visible in metrics.

### 5. Projection MITM Filters

A combined projection reachability filter may prune branches that every
individual projection fails to reject. This is not summing heuristics. It is
checking exact reachability in a combined abstraction.

Start small:

```text
bridge tuple only
center orbit + bridge
coarse edge bucket + bridge
edge bucket + center-pair
```

Exact no-false-negative data structures are required for proof pruning.

### 6. Cost-Partitioned PDBs

If the project wants stronger-than-max heuristics, explore operator cost
partitioning. Assign each move fractional or integer-scaled costs across
projections so total move cost across projections is never more than 1. Then
weighted PDB distances can be summed safely.

This is more complex, but it is one of the principled ways to get stronger
admissible pruning.

### 7. Candidate Feedback Loop

Use verifier output to rank candidates:

```text
survivor count at depth 18/19/20
nodes per survivor branch
branch variance
children that preserve high h
orbit conflict fields
macro provenance
proof survival depth
```

The candidate finder should optimize for "likely to survive the next proof
depth", not just "highest current h".

## What A Future Agent Should Be Asked

Good prompts for a stronger agent:

```text
Design a stable branch-ledger proof format that allows changing batch size and
worker count while safely preserving completed verifier work.

Find a correctness-safe projection MITM filter that can reject target-depth-20
branches before GPU suffix expansion.

Given current benchmark rows, propose an autotuner for prefix depth, recursive
depth, batch size, and checkpoint cadence.

Design a proof manifest/checker that can audit a lower-bound proof without
rerunning the whole search.

Find additional regular FTO commutation or symmetry pruning rules that preserve
optimality and can be tested against the current CPU/GPU verifier.

Propose a candidate-ranking model that uses verifier branch telemetry to pick
states likely to raise the lower bound.
```

## What Not To Do

Avoid these unless there is a formal proof and tests:

```text
sum projection distances directly
use macro/beam/orbit-pressure scores as verifier pruning
trust an approximate hash or Bloom filter to skip proof branches
reuse active-depth checkpoints after changing branch generation
compare recursive-depth settings by raw node count alone
treat individual lower-bound proofs as a global God's-number proof
```

## Recommended Next Implementation Order

The most coherent next path is:

```text
1. Promote the branch ledger from progress artifact to proof/resume primitive.
2. Add stronger proof manifests with hashes and rule versions.
3. Add CPU/GPU differential tests for every verifier pruning rule.
4. Add split-depth autotuning on sampled survivor branches.
5. Add async/double-buffered GPU work feeding.
6. Prototype exact projection MITM filters.
7. Feed verifier telemetry back into candidate ranking.
8. Only then revisit larger center tables, phase solvers, or bucket proofs.
```

The current app is already fast enough to make bad proof architecture expensive.
The next big wins should make proof work more durable, more schedulable, and
more aggressively pruned before search explodes.
