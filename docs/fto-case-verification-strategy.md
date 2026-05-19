# FTO Case Verification Strategy

Last updated: 2026-05-19.

This document describes the current strategy for verifying individual regular
FTO lower-bound cases. It is written as context for another model or engineer
to reason about verifier improvements.

The scope here is case verification:

```text
given one candidate scramble and a target depth d,
prove there is no solution through d,
therefore that candidate has distance at least d + 1
```

This does not prove a global God's number or an upper bound for all FTO states.

## Current Proof Shape

The verifier is an optimal IDA* style search over the regular FTO move graph.
For a lower-bound case, the verifier checks each depth up to the requested
maximum. A successful lower-bound proof means every path of length <= d has
been exhausted without finding the solved state.

The proof artifact is a JSONL report under `data/proofs/`. Important fields
include:

```text
name
max_depth
proved_no_solution_through
found
nodes
time_ms
gpu_prefix_score_ms
gpu_ida_ms
gpu_ida_nodes
gpu_ida_batches
gpu_ida_queue_wait_ms
gpu_heuristic_stack
gpu_child_evaluated
gpu_child_pruned
gpu_child_prune_percent
checkpoint_path
```

The durable interpretation is:

```text
proved_no_solution_through = d
certified lower bound = d + 1
```

The current strongest completed proof is:

```text
proof: data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl
case: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
status = ok
found = false
proved_no_solution_through = 20
certified lower bound = 21
nodes = 31,500,033,706,264
time_ms = 177,026,470
```

A checkpoint can show active-depth progress, but it is not a final proof. Only
a completed proof row with `status=ok` and `found=false` certifies the next
lower bound.

## State And Heuristic Rules

The verifier must preserve these correctness rules:

- Regular centers are identical by color.
- Projection distances are admissible lower bounds.
- Projection heuristics are combined by `max(...)`, not `sum(...)`, unless a
  formal cost-partitioning proof is added.
- Any pruning rule must preserve optimality.
- Candidate-search tricks, macros, beam mutation, and orbit-pressure scores are
  not proof rules unless separately proven admissible.

Current heuristic stack:

```text
h(state) = max(
    edge PDB distance,
    vertex PDB distance,
    center orbit distances,
    center pair distances,
    center bridge projection distances
)
```

The full edge PDB is currently the strongest single table. The center-bridge
tables help both candidate selection and verifier pruning.

## Current CPU/GPU Split

The verifier is not a pure GPU recursive search. The CPU still owns the proof
bookkeeping and irregular tree-control logic. The GPU is used for bulk regular
work.

CPU responsibilities:

- Load PDBs and verifier cases.
- Parse proof/checkpoint state.
- Iterate depths.
- Generate and order top-level/prefix branches.
- Apply correctness-preserving move pruning.
- Maintain proof rows, node counts, and checkpoint metadata.
- Resume or reject checkpoint progress if knobs no longer match.

GPU responsibilities:

- Score large batches of shallow prefixes against edge and bridge tables.
- Reject prefixes whose projection heuristic already exceeds remaining depth.
- Expand selected survivor prefixes for a fixed recursive suffix depth.
- Evaluate the enabled suffix heuristic stack in CUDA. By default this now
  matches the CPU projection stack: edge, vertex, center orbit, center pair,
  and center bridge. The old edge-plus-bridge CUDA suffix heuristic remains
  available with `--gpu-legacy-heuristic` for before/after benchmarks.
- Prune suffix children before pushing them onto the GPU DFS stack when the
  full enabled projection heuristic cannot fit in the remaining depth after
  that move.
- Return `found solution?`, node counts, and GPU timing counters.

This split is intentional. The GPU gets fixed-depth, packed, batchable work.
The CPU keeps the irregular recursive proof logic and durable artifact handling.

## Current Verifier Modes

### CPU

CPU mode runs the whole IDA* traversal on the CPU. It is the simplest baseline
and useful for shallow tests and correctness comparisons.

### GPU Prefix

GPU-prefix mode sends a batch of shallow prefixes to CUDA for bulk edge/bridge
scoring. Prefixes that fail the admissible bound are rejected before the CPU
does deeper search.

Useful knobs:

```text
--gpu-prefix-depth N
--gpu-prefix-batch N
```

### GPU Recursive IDA

GPU-recursive mode keeps the CPU in charge until a survivor prefix reaches the
split point. Then CUDA expands/checks a fixed-depth suffix batch.

Useful knobs:

```text
--gpu-prefix-depth 5
--gpu-prefix-batch 262144
--gpu-recursive-ida
--gpu-recursive-depth 12
--gpu-recursive-batch 262144
```

The current 3050 default is recursive depth 12. Benchmarks showed that it moves
essentially all counted suffix nodes into CUDA for current lower-bound probes
and avoids expensive CPU split generation at the deepest proven depths. Node
counts across different recursive depths are not directly comparable because
deeper GPU suffix kernels count more internal GPU nodes. Wall time and GPU node
percentage are the primary comparison signals.

The verifier accepts recursive depth up to 14 for target-depth-20 experiments.
Depth 14 reduces CPU split plies for lower-21-style runs, but it was slower on
the lower18 benchmark, so it is an opt-in experiment rather than the default.

The CPU split generator still owns move ordering and proof bookkeeping, but it
now carries edge and center-bridge ranks forward while generating split leaves.
That keeps the handoff to CUDA cheap and avoids rebuilding the same child state
just to order moves.

The GPU suffix input now also carries compact vertex, center-orbit, and
center-pair ranks. Existing verifier switches still apply and disable the same
projection on GPU:

```text
--no-vertex-pdb
--no-center-pdb
--no-center-pair-pdb
```

## Pruning And Search Order

Current correctness-preserving pruning includes:

- IDA* bound pruning with admissible projection distances.
- Child heuristic reuse from move ordering, so a child scored for ordering does
  not need to be rescored before recursive entry.
- Early child rejection when the known admissible child score exceeds remaining
  depth.
- GPU suffix child compatibility pruning. For each legal child inside the CUDA
  suffix DFS, the kernel updates exact projection ranks, evaluates the enabled
  projection heuristic, and skips the child when it cannot solve within the
  remaining suffix depth.
- Adjacent commuting opposite-face canonicalization for:

```text
R / BL
L / BR
U / D
F / B
```

The commutation pruning keeps one ordering of adjacent commuting opposite-face
turns. It is enabled by default and can be disabled with:

```text
--no-commutation-pruning
```

Move ordering improves runtime but does not by itself prove anything. It is a
tree-search efficiency choice.

## Resume Strategy

Verifier runs can last hours or days, so restart tolerance is part of the proof
strategy.

When `--proof-out` is set, the verifier writes a sidecar checkpoint by default:

```text
data/proofs/case.jsonl
data/proofs/case.jsonl.checkpoint.jsonl
```

The checkpoint records:

```text
name
line
max_depth
completed_no_solution_through
active_depth
active_prefix_depth
completed_survivors
active_survivor_count
active_depth_nodes
nodes_by_depth
scramble
```

Completed depth checkpoints are written after a full no-solution depth
finishes. During GPU-recursive verification, active-depth checkpoints are also
written after deterministic survivor-prefix chunks. This limits lost work after
a reboot.

By default, `--checkpoint-survivors 0` uses an automatic survivor cadence based
on GPU batch size and split depth so checkpointing does not force tiny CUDA
batches. Pass an explicit `--checkpoint-survivors N` when minimizing lost work
is more important than maximum throughput.

Active-depth runs also write a branch ledger next to the proof by default:

```text
proof.jsonl.branches.jsonl
```

Each row records a completed survivor-prefix range, active depth, prefix depth,
node totals, and GPU totals. The current resume path still uses the compact
checkpoint sidecar, but the ledger gives us durable audit chunks and a clean
path toward multi-worker proof coverage.

Resume is guarded by:

```text
same scramble
same case line/name
same active prefix depth
same survivor count
```

If verifier knobs change enough to produce a different survivor set, the active
branch checkpoint must not be reused.

To disable resume:

```text
--no-resume-checkpoint
```

To skip already proven lower depths for the same candidate:

```text
--start-depth N --assume-no-solution-through N-1
```

Example: if a candidate is already proven through depth 18 and we want to test
depth 19/20, start at 19 and assume no solution through 18.

## Current Deep-Probe Command Shape

The current direct verifier shape for a lower-21 attempt is:

```powershell
.\build\fto_verify_cases.exe --cases tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt --jsonl --proof-out data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl --start-depth 20 --assume-no-solution-through 19 --gpu-prefix-depth 5 --gpu-prefix-batch 262144 --gpu-recursive-ida --gpu-recursive-depth 12 --gpu-recursive-batch 262144
```

The exact case path and proof path change per candidate. The important shape is
full edge PDB, all center-bridge PDBs, GPU prefix depth 5, GPU recursive depth
12, large batches, and resumable proof output.

The full edge PDB and standard 8 bridge PDBs are loaded from their conventional
local paths by default. Use explicit PDB arguments only for nonstandard tables,
or `--no-default-pdbs` for shallow CPU-only checks.

## Monitoring Strategy

The web monitor reads proof rows and verifier checkpoint sidecars. It should
answer:

```text
what is the strongest certified lower bound?
which depth is currently active?
how many survivor-prefix branches are done?
how many remain?
how many active-depth nodes have been counted?
is a verifier process still running?
when did the checkpoint last update?
```

For active lower-bound work, the most important monitor fields are:

```text
completed_no_solution_through
certified_lower_bound
active_depth
completed_survivors
active_survivor_count
survivor_progress_percent
remaining_survivors
active_depth_nodes
checkpoint mtime
```

This is branch progress, not exact wall-time progress. Some branches may be
much more expensive than others.

## Benchmark Strategy

Use `tools\benchmark_verify.ps1` before and after verifier changes. Compare the
same case, same depth, same PDBs, and same GPU knobs.

Useful profiles:

```text
cpu
gpu-prefix
gpu-recursive
```

Most useful metrics:

```text
wall_ms
case_time_ms
nodes
nodes_per_wall_second
gpu_ida_nodes
gpu_ida_ms
gpu_ida_nodes_per_second
gpu_ida_node_percent
gpu_ida_batches
gpu_ida_queue_wait_ms
gpu_heuristic_stack
gpu_child_prune_percent
failed
```

Interpretation rules:

- `failed` must stay zero.
- Wall time beats raw node count for performance decisions.
- `gpu_ida_node_percent` tells whether work is actually moving to CUDA.
- `gpu_ida_queue_wait_ms` indicates CPU/GPU scheduling friction.
- `gpu_heuristic_stack` confirms which projection tables the CUDA suffix kernel
  actually used.
- `gpu_child_prune_percent` estimates how much internal CUDA child work was
  rejected by full projection compatibility pruning before stack push.
- Compare recursive-depth changes carefully because node accounting changes.

## Known Bottlenecks

Current depth-20/21-style verification is still hard because:

- IDA* tree growth is enormous near the target depth.
- The CPU still orchestrates prefix generation and proof bookkeeping.
- GPU kernels work best on regular fixed-depth suffix batches, while the search
  tree is irregular.
- Some survivor branches are dramatically harder than average.
- More GPU nodes per second does not help if too few branches reach GPU batches.
- Stronger candidates often make verifier proofs harder, not easier.

The current direction is to increase the fraction of verifier work that becomes
large, useful GPU batches without losing proof correctness.

## Improvement Levers

### Stronger admissible projections

More pruning is better than faster traversal. Candidate ideas:

- Better center/bridge projections.
- Larger or combined center tables if memory allows.
- Additional admissible orbit projections.
- Benchmark full GPU projection pruning against `--gpu-legacy-heuristic` and
  `--no-gpu-child-pruning` on lower17/lower18 before changing the production
  lower-21 run shape.
- Projection MITM filters for deep verifier probes.
- Symmetry-reduced projection tables.

Constraint: combine with `max(...)` unless a real cost partition exists.

### Better split frontier

The GPU should receive fewer tiny tasks and more large, coherent batches.
Possible work:

- Tune prefix depth versus recursive depth per target depth.
- Batch more surviving prefixes before CPU fallback.
- Use deterministic prefix ordering that improves checkpoint locality.
- Build a persistent GPU work queue where CPU feeds frontier chunks and CUDA
  continuously expands suffix batches.

### GPU leaf expansion kernel

A useful next GPU architecture is:

```text
CPU creates packed partial states at a split depth
GPU expands each partial state for k plies
GPU applies projection bounds at each internal level
GPU returns found/no-found and exact node counts
CPU records proof progress by prefix chunk
```

This keeps recursion bounded and regular enough for CUDA while preserving CPU
proof control.

### Checkpoint granularity

Current active-depth checkpoints are by survivor-prefix chunks. Improvements:

- Make checkpoint chunk size configurable.
- Record branch ranges with stable IDs.
- Store completed branch bitmaps for active depth if the survivor set is large.
- Support multiple proof workers sharing a branch ledger.
- Store enough metadata to safely resume after changing non-branch-affecting
  settings while rejecting unsafe changes.

### Parallel CPU/GPU overlap

Potential improvements:

- CPU prepares the next prefix batch while GPU expands the current one.
- Multiple CUDA streams if memory and scheduling overhead justify it.
- Async checkpoint writes through a bounded queue.
- Separate proof reporting from hot search loops.
- Batch PDB/table transfers and keep device memory resident.

### More proof-aware candidate selection

Candidate h-value is not the same as proof difficulty. Good candidates for
raising lower bounds are those likely to survive deeper depths. Useful signals:

- High edge distance.
- High bridge distance.
- High center/center-pair distances.
- Orbit conflict score.
- Low escape-move count.
- Hard child profile: many children keep high h.
- Macro-generated states that preserve edge difficulty while increasing center
  pressure.

Verifier feedback should flow back into candidate ranking:

```text
which candidates reached deeper active depths?
which candidates had many survivor prefixes?
which candidates took unusually high nodes at a fixed depth?
which candidate features predicted proof hardness?
```

## Correctness Risks To Watch

- Accidentally treating regular centers as labeled centers.
- Summing projection distances without cost partitioning.
- Reusing an active-depth checkpoint after changing prefix depth or survivor
  generation.
- Using candidate-search macro logic as if it were admissible verifier pruning.
- Changing move canonicalization without tests proving no solution paths are
  removed.
- Comparing benchmarks with different recursive depths as though node counts
  are equivalent.
- Trusting a partial checkpoint as a final proof.

## Questions For Further Optimization

These are the highest-value questions for a stronger model to reason about:

1. What is the best CPU/GPU split depth for target depths 19, 20, and 21 on a
   3050-class GPU?
2. Can we derive a stronger admissible projection that prunes more depth-20
   survivor branches without requiring an infeasible table?
3. Can the survivor-prefix set be represented as a stable branch ledger so
   proof work can resume, split across machines, or run in parallel?
4. Can GPU suffix expansion perform internal heuristic pruning cheaply enough
   to beat CPU recursion by a large margin?
5. Can verifier feedback train a better candidate-ranking function for lower
   bound 21+ attempts?
6. Which commutation/symmetry reductions are safe for regular FTO and worth
   implementing in the verifier?
7. Is there a projection-MITM test that can reject whole prefix families before
   IDA* suffix expansion?

## Desired End State

For individual hard cases, the ideal verifier should:

```text
load trusted PDBs
resume from a durable branch ledger
prove one target depth at a time
keep the GPU continuously fed with fixed-depth suffix batches
write frequent nonblocking checkpoints
emit enough telemetry to explain progress and bottlenecks
produce compact JSONL proof artifacts
make failed/resumed/repeated runs auditable
```

That still only proves lower bounds for selected cases. A global God's-number
proof requires a future bucket/coset proof layer.
