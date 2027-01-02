The document is directionally strong. It correctly separates “case lower-bound proof” from any global God’s-number proof, keeps the admissibility rules explicit, treats partial checkpoints as non-final, and avoids unsafe tricks like summing unrelated projection distances or using candidate-search macros as proof pruning. The biggest remaining opportunity is not just “make CUDA faster”; it is to make the proof work more ledger-based, more auditable, more parallel, and more aggressively pruned before expensive suffix expansion.

## Main diagnosis

The current architecture has three pressure points.

First, the verifier still thinks in terms of a long-running process rather than a durable set of independently verifiable proof tasks. Checkpoints help, but the active-depth work is still too tied to one run configuration.

Second, the GPU is being used for fixed-depth suffix work, which is sensible, but the CPU still has too much responsibility for feeding it. Any queue starvation, uneven survivor branch cost, or too-shallow split wastes GPU throughput.

Third, the heuristic stack is admissible but probably leaving pruning power unused. The current `max(...)` combination is correct, but it loses information about compatibility between projections. That is where the next big pruning improvement may come from.

## Highest-value solution: stable branch ledger

Make the active depth a deterministic ledger of branch work, not just a checkpoint sidecar.

For a target depth `D`, choose a proof prefix depth `p`. Generate every legal canonical prefix at depth `p` in a stable order. Give each prefix a stable branch ID, such as its rank in canonical prefix order. Then record:

```json
{
  "case_id": "hash of scramble and move model",
  "target_depth": 20,
  "prefix_depth": 5,
  "move_order_version": "...",
  "canonicalization_version": "...",
  "heuristic_manifest_hash": "...",
  "pdb_hashes": ["..."],
  "survivor_count": 449280,
  "completed_branch_bitmap": "...",
  "failed_or_found": false
}
```

This makes resume much safer. Batch size, CUDA stream count, checkpoint interval, and worker count can change without invalidating completed branch IDs. Prefix depth, move generation, canonicalization, PDB set, or survivor-generation rules still invalidate the ledger.

This also unlocks multi-worker verification. Several CPU/GPU workers can claim branch ranges from the same ledger, finish them independently, and write signed or hash-linked completion records. The final proof becomes: every survivor branch was assigned, completed, and reported no solution.

This should be the first major architecture change.

## Proof artifact improvement

The JSONL proof should include a stronger manifest. Right now the document lists useful fields like `proved_no_solution_through`, node counts, GPU timings, and checkpoint paths. Add fields that make the result auditable later:

```json
{
  "verifier_git_commit": "...",
  "binary_hash": "...",
  "cuda_kernel_hash": "...",
  "move_table_hash": "...",
  "regular_center_model_hash": "...",
  "edge_pdb_sha256": "...",
  "bridge_pdb_sha256": ["..."],
  "heuristic_rule": "max(edge, vertex, center_orbit, center_pair, bridges)",
  "canonicalization_rule_version": "...",
  "branch_ledger_hash": "...",
  "proof_depth": 20,
  "result": "no_solution"
}
```

This matters because a lower-bound proof is only as trustworthy as the exact verifier, move model, PDBs, and pruning rules used to produce it.

Also add an independent “proof checker” mode. It does not need to re-run the whole search. It should validate the manifest, PDB hashes, branch ledger coverage, checkpoint consistency, and any found-solution path if one exists. For shallow depths, it should also compare CPU and GPU results exactly.

## CPU/GPU split: stop using one fixed default

The current default of prefix depth 5 and recursive depth 10 may be good for a 3050-class GPU, but it should not be treated as globally optimal.

Add an autotuning probe before each hard run. For the same candidate and target depth, test a small deterministic sample of survivor prefixes under combinations like:

```text
prefix depth:     4, 5, 6, 7
GPU suffix depth: 8, 10, 12
batch size:       65536, 131072, 262144
```

Pick the setting that minimizes predicted wall time, not raw node count.

The predictor should use:

```text
survivor rate
average GPU suffix time
GPU queue wait
CPU prefix-generation time
checkpoint overhead
hard-branch variance
GPU node percentage
```

The important detail is hard-branch variance. Equal numbers of survivor prefixes are not equal amounts of work. Once enough telemetry exists, chunks should be sized by estimated cost, not by branch count.

## GPU architecture recommendation

Move toward a persistent GPU work queue.

The better shape is:

```text
CPU:
  generates stable survivor branch chunks
  packs states
  submits chunks to a bounded GPU queue
  writes ledger progress asynchronously

GPU:
  keeps PDBs resident
  expands fixed-depth suffixes
  applies admissible pruning internally
  returns found/no-found, exact node counts, and optional solution path
```

Use double buffering: while the GPU expands chunk `n`, the CPU prepares chunk `n+1` and checkpoint writing happens outside the hot loop.

Inside the GPU kernel, avoid recursive control flow. Use an explicit bounded stack per thread, warp, or block. For irregular heavy branches, use work splitting: if one branch explodes, split it into smaller sub-branches and return them to the queue instead of letting it become a straggler.

The GPU should also keep all PDBs resident in device memory. Repeated table transfer would be a major waste. The document already points in this direction, but the next step is making queue starvation and transfer overhead visible in telemetry.

## Add threshold PDB filters

For IDA\* pruning, the most common question is often not “what is the exact heuristic value?” but “is `h > remaining_depth`?”

Precompute threshold bitsets for important PDBs:

```text
edge_dist_gt_0
edge_dist_gt_1
...
edge_dist_gt_20
bridge_dist_gt_0
bridge_dist_gt_1
...
bridge_dist_gt_20
```

Then the GPU can often reject a node with a smaller and cheaper lookup before loading full PDB values. Exact heuristic values can still be loaded only for survivors that need ordering or deeper processing.

This is correctness-safe because the bitset is derived from the exact admissible PDB. A false positive in the sense of “maybe survives” is harmless. A false rejection would be unsafe, so the bitset builder needs tests and hashes.

This is a practical near-term optimization.

## Stronger admissible pruning: combined projection MITM

The most promising pruning idea is a combined-projection meet-in-the-middle filter.

Current heuristic:

```text
h(state) = max(edge, vertex, centers, bridges)
```

This is safe, but it loses joint information. A state may look reachable within `r` moves in every individual projection, while the tuple of projections is not jointly reachable within `r` moves.

Build a reverse table from solved state in a combined projected space:

```text
T_r = all tuples reachable from solved within r moves:
      (edge_projection, bridge_projection, center_projection, ...)
```

During verification, for a prefix state with `r` moves remaining, compute the same tuple. If the tuple is not in `T_r`, then no real suffix of length `r` can solve it, so the branch can be rejected.

This is not summing heuristics. It is exact reachability in a combined abstraction, so it can be admissible.

The table may be large, so start small:

```text
bridge tuple only
bridge + coarse edge projection
center orbit + bridge projection
edge bucket + bridge projection
```

Use exact sorted tables or deterministic perfect-hash sets for final proof runs. A Bloom filter can be used as a prefilter only if it has no false negatives, but final auditability is easier with exact data.

This could reject whole prefix families before expensive GPU suffix expansion.

## Consider cost-partitioned PDBs

The document correctly says projections must be combined with `max(...)` unless a formal cost-partitioning proof is added. A real solution is operator cost partitioning.

For projections `P1, P2, ..., Pn`, assign each real move `m` costs:

```text
c1(m), c2(m), ..., cn(m)
```

with:

```text
c1(m) + c2(m) + ... + cn(m) <= 1
```

Then build weighted PDBs under those move costs and use:

```text
h(state) = h1(state) + h2(state) + ... + hn(state)
```

This can be admissible even when projections overlap, because each real move pays at most one total unit of cost across all abstractions.

Use integer-scaled costs to avoid floating-point proof problems. This is more complex than `max(...)`, but it is one of the few principled ways to get stronger pruning without cheating.

## Branch deduplication

At the prefix frontier, two different move sequences may occasionally reach the same state or equivalent search context. If so, only one suffix search is needed.

Deduplicate by:

```text
packed state
remaining depth
last move / canonicalization context
regular-center representation
```

Do not deduplicate by hash alone unless collisions are resolved by comparing the full packed state. A false duplicate would be proof-unsound.

This may or may not save much, but it is cheap to measure once the branch ledger exists.

## Improve move-order and canonicalization safely

The current commuting opposite-face canonicalization is plausible and useful, but it deserves a dedicated proof test suite.

Add tests that check:

```text
canonicalized search finds the same minimum depth as uncached/uncanonicalized search for many random shallow states
every pruned adjacent commuting pair has an allowed equivalent ordering
canonicalization never removes all representatives of a solution path
CPU and GPU use exactly the same rule
```

More symmetry reductions may be possible, but they should be added only after the branch ledger and proof manifest can record the exact symmetry/canonicalization version. Symmetry mistakes are one of the easiest ways to create a false lower-bound proof.

## Make checkpointing proof-grade

Current checkpoints are useful, but active-depth checkpoints should become chunk-level records.

Each completed chunk should record:

```json
{
  "target_depth": 20,
  "branch_id_start": 102400,
  "branch_id_end": 106495,
  "status": "no_solution",
  "node_count": 123456789,
  "worker_id": "...",
  "kernel_hash": "...",
  "started_at": "...",
  "finished_at": "...",
  "chunk_hash": "..."
}
```

Then the final proof only accepts depth `D` when every survivor branch ID has exactly one valid completed record and no chunk reports a found solution.

This also makes the web monitor more meaningful. It can show true ledger coverage, not just “survivor prefixes completed by the current process.”

## Benchmarking changes

The benchmark suite should have three layers.

First, correctness gates:

```text
CPU and GPU agree on shallow cases
resume and no-resume produce same proof result
different batch sizes produce same branch completion
commutation on/off preserves minimum solution depth
PDB hashes match manifest
```

Second, performance gates:

```text
wall time
GPU queue wait
GPU occupancy proxy
chunks per second
survivors per second
nodes per second
checkpoint overhead
hardest chunk time
median chunk time
p95 chunk time
```

Third, regression corpus:

```text
easy solved-near states
known lower-18 cases
known lower-19 cases
current lower-20 candidate
synthetic high-survivor hard branches
```

The most important new metric is not total nodes. It is “time to complete the active-depth survivor ledger.”

## Candidate ranking feedback

Candidate search should use verifier feedback, but never as proof logic.

Track features like:

```text
edge distance
bridge distance
center pair distance
orbit conflict score
number of children that keep high h
depth-19 survivor count
depth-20 partial survivor count
nodes per survivor branch
hardest-child profile
```

Then rank candidates by expected chance of surviving depth 20 or 21, not just by raw heuristic score. A candidate with slightly lower `h` but many high-h children may be better than one with a high initial score and many escape moves.

This is probably important because the document already notes that stronger candidates can be harder to prove, not easier.

## What I would not do

Do not sum projection distances without cost partitioning.

Do not use beam-search, macro, mutation, or orbit-pressure logic inside the verifier unless it becomes a formally admissible pruning rule.

Do not treat checkpoint progress as proof.

Do not compare recursive-depth settings by raw node count. Compare wall time and completed ledger work.

Do not use approximate duplicate detection for pruning. Approximate structures are fine for “maybe search this,” but not for “skip this.”

## Recommended implementation order

Start with proof safety and resumability:

```text
1. Add full proof manifests with hashes and rule versions.
2. Add CPU/GPU differential tests for shallow depths.
3. Convert active-depth checkpoints into a stable branch ledger.
4. Add chunk-level completion records and async checkpoint writing.
```

Then improve throughput:

```text
5. Add split-depth autotuning.
6. Add GPU persistent queue with double buffering.
7. Add threshold PDB rejection filters.
8. Add adaptive chunk sizing based on measured branch cost.
```

Then pursue stronger pruning:

```text
9. Prototype combined-projection MITM filters.
10. Explore cost-partitioned PDBs.
11. Test branch deduplication at the split frontier.
12. Feed verifier telemetry back into candidate ranking.
```

My strongest recommendation is: build the branch ledger before making major GPU changes. It gives safer resume, parallel verification, better monitoring, better benchmarking, and a cleaner final proof story. After that, the biggest likely pruning win is a combined-projection MITM filter, because it can be stronger than `max(...)` while still remaining admissible.
