According to a document from 2026-05-16, your app is already a serious lower-bound verifier, but its weak spots are not just speed: active-depth progress is tied to one run configuration, the branch ledger is not yet the proof primitive, hard-branch variance is not used for scheduling, GPU work can starve, and the projection stack may still be leaving pruning power unused.

Here are concrete new solutions I would add.

## 1. First-move compatibility masks

This is the best “new pruning without unsafe summing” idea.

For every projection table, store not only:

```text
distance_to_solved[projection_state]
```

but also:

```text
first_move_mask[projection_state][remaining_depth]
```

The mask is 16 bits. Bit `m` is set if projection state `p` can still reach the solved projection within `r` moves using move `m` first.

At verifier node:

```text
mask =
    edge_first_move_mask[E][r]
  & center0_first_move_mask[C0][r]
  & center1_first_move_mask[C1][r]
  & bridge_first_move_mask[B0][r]
  & bridge_first_move_mask[B1][r]
  & ...
```

If `mask == 0`, prune the node.

Why this is safe: any real full-puzzle solution must have a first move that is valid in every projection. If no move is valid in all projections, no full solution can exist from that node.

This is stronger than:

```text
max(edge_h, center_h, bridge_h)
```

because two projections can both say “distance is low enough,” but disagree on which first moves are possible.

Implementation target:

```cpp
uint16_t allowed_moves_projection(rank, remaining_depth);
uint16_t allowed = edge_mask & center0_mask & center1_mask & bridge_mask;
if (allowed == 0) return NO_SOLUTION;
```

Use it both for pruning and move ordering. Try moves in `allowed` first and skip non-allowed moves entirely.

The report says projection distances must stay admissible and combined with `max(...)` unless cost partitioning is proven; this mask method avoids summing while still extracting more information from the same projections.

## 2. Two-move compatibility masks

After first-move masks work, extend them to move pairs.

Store:

```text
first_two_move_mask[projection_state][remaining_depth]
```

This can be a 16×16 bitset, or a compact list of legal reduced move pairs.

At a node, intersect projection pair masks:

```text
pair_mask =
    edge_pair_mask
  & center_pair_mask
  & bridge_pair_mask
```

If empty, prune. If not empty, use it to restrict the first two plies.

This gives more pruning than first-move masks because many projections agree on move 1 but disagree on move 2.

Memory is still manageable for small projections. For the big edge table, start with only first-move masks, or store two-move masks only for high-distance edge states.

## 3. Exact projection MITM rejection table

The report already mentions projection MITM filters, but I would make the first version very specific: build an exact reachability table for a combined projection, not a scalar PDB.

Example combined projections:

```text
bridge_tuple
center0 + bridge
center1 + bridge
coarse_edge_bucket + center_pair
```

For each remaining depth `r`, precompute:

```text
reachable_projection_states_within_r
```

Then during verification:

```cpp
if (!reachable_r.contains(project(state))) {
    prune;
}
```

Why this is safe: if a full FTO state can solve in `r` moves, then every exact projection of that state must also be reachable in `r` moves. This is a one-sided rejection test. It never proves solvability; it only safely proves impossibility.

Use exact bitsets, sorted vectors, or perfect hashes. Do not use Bloom filters for proof pruning.

A good first target:

```text
center0_rank, center1_rank, bridge_selector
```

or:

```text
center_pair_projection, bridge_projection
```

The app already has center orbit, center-pair, edge, and center-bridge coordinates, so this fits the existing architecture.

## 4. Stable branch ledger with interruptible-worker leases

Turn each survivor branch into a claimable proof job.

Current checkpoints can resume only if scramble, case, active prefix depth, and survivor count match; the report says changing prefix depth or survivor generation can invalidate active-depth resume.

Replace that with a stable ledger:

```json
{
  "case_hash": "...",
  "target_depth": 20,
  "branch_id": 184219,
  "prefix_moves": "R U F' ...",
  "prefix_state_hash": "...",
  "remaining_depth": 15,
  "status": "done",
  "nodes": 93218422,
  "result": "no_solution",
  "worker": "salad-4090-03",
  "proof_hash": "..."
}
```

Add worker leases:

```json
{
  "branch_id": 184220,
  "status": "claimed",
  "claimed_by": "salad-4090-01",
  "lease_until": "2026-05-16T22:15:00Z"
}
```

If a rented interruptible machine dies, another worker can reclaim expired branches.

This makes rented GPUs much cheaper to use because you can safely run many short jobs and lose only the current branch chunk.

## 5. Hard-branch scheduler

The report says some survivor branches are much harder than others, and branch progress is not exact wall-time progress.

So do not process branches in simple ID order. Give each branch a predicted cost:

```text
branch_cost_score =
    alpha * child_survivor_count
  + beta  * estimated_nodes_from_probe
  + gamma * low_prune_rate
  + delta * high_remaining_depth
```

Then schedule:

```text
hard branches first
medium branches next
easy branches last
```

This matters because if hard branches are left until the end, your progress bar can show 95% complete while the real runtime is much worse.

Implementation:

```text
1. Generate survivor branches.
2. Run a shallow probe on each branch, maybe 1,000 to 100,000 nodes.
3. Store estimated cost in branch ledger.
4. Sort by estimated cost descending.
5. Let workers claim hardest unclaimed branch first.
```

This also helps multi-GPU runs because hard branches get spread across machines instead of clustering at the end.

## 6. Per-branch recursive-depth autotuning

The report suggests autotuning split depth per case, using combinations like prefix depth 4 to 7 and recursive depth 10, 12, or 14.

I would go one level deeper: autotune per branch class.

Branches can differ a lot. Some should run with:

```text
recursive depth 10
```

Others may be better with:

```text
recursive depth 12 or 14
```

Add a pilot phase:

```text
for each branch class:
    run 100 sample suffixes at depth 10
    run 100 sample suffixes at depth 12
    run 100 sample suffixes at depth 14
    choose best wall-time-per-completed-branch
```

Then branch ledger entries get a suggested profile:

```json
{
  "branch_id": 184219,
  "profile": "gpu_rd12_batch262k"
}
```

This avoids one global setting being bad for half the tree.

## 7. Persistent GPU queue with double buffering

The report already says the CPU owns irregular proof control while CUDA handles fixed-depth suffix batches. The next step is to prevent CPU/GPU bubbles.

Use two pinned host buffers and two device buffers:

```text
CPU fills host_buffer_A
GPU processes device_buffer_A
CPU fills host_buffer_B while GPU runs
GPU processes device_buffer_B
async writer records completed branch ranges
```

Add metrics:

```text
gpu_busy_ms
gpu_idle_waiting_for_cpu_ms
cpu_waiting_for_gpu_ms
writer_backpressure_ms
```

The report already tracks useful benchmarking fields like `gpu_ida_node_percent`, `gpu_ida_batches`, and `gpu_ida_queue_wait_ms`; this solution makes those metrics actionable.

## 8. Proof-aware candidate ranking model

The candidate finder currently has many fields like `edge_h`, `center_bridge_h`, `center_bridge_pressure`, `orbit_conflict_score`, `orbit_escape_moves`, and macro information; the report is clear that most of these are tie-breakers and not verifier pruning rules.

Use verifier telemetry to train a simple ranking model:

```text
features:
    edge_h
    center_h
    center_pair_h
    center_bridge_h
    bridge_pressure
    orbit_conflict_score
    orbit_escape_moves
    child_high_h_count
    macro_applied
    macro_length

labels:
    survived_depth_18
    survived_depth_19
    survivor_count_at_depth_20
    nodes_per_survivor
    proof_time
```

Start with a simple scoring model, not deep learning:

```text
score =
    3.0 * survived_previous_probe
  + 2.0 * log(nodes_at_depth_19)
  + 1.5 * child_high_h_count
  + 1.0 * bridge_pressure
  - 1.0 * escape_moves
```

Then periodically refit weights from actual verifier results.

The point is to stop optimizing only for high heuristic value and start optimizing for “likely to survive the next proof depth,” which the report explicitly identifies as the better goal.

## 9. Threshold full-center oracle

The report says the full two-center-orbit coordinate is too large for a simple local table:

```text
369,600^2 = 136,604,160,000 center states
```

and that this is why smaller center projections are currently used.

A full byte PDB is too big, but a threshold oracle may be feasible:

```text
one bit per full center state = about 17.1 GB
```

Build a bitset for one cutoff:

```text
center_solvable_within_10
center_solvable_within_11
center_solvable_within_12
```

You do not need all depths at once. For a deep verifier run, load only the cutoff bitset that matches the current suffix depth.

Query:

```cpp
if (!center_threshold_bitset[full_center_pair_rank]) {
    prune;
}
```

This is stronger than separate C0/C1 distances because it captures interaction between the two center orbits.

This is a good 24GB/32GB rental-GPU experiment. It may not fit comfortably alongside every other table, but it is exactly the kind of thing to test on a 4090 or 5090.

## 10. Branch-family certificates

Instead of proving only individual survivor branches, group branches that share the same projected suffix condition.

Example key:

```text
remaining_depth
last_move
edge_rank_bucket
center_bridge_tuple
center_pair_rank
allowed_move_mask
```

If many branches share the same key, cache the result:

```json
{
  "family_key": "...",
  "remaining_depth": 12,
  "result": "all_members_need_deeper_search",
  "safe_rejection": true
}
```

This is not a substitute for full proof, but it can avoid recomputing the same projection rejection and move-mask logic thousands of times.

Keep it conservative: only cache exact projection facts, not approximate “seems hard” facts.

## Implementation order I’d use

First, implement **first-move compatibility masks**. It is the best balance of safety, memory, and pruning power.

Second, build the **stable branch ledger with leases**. This makes Salad/interruptible GPUs practical.

Third, add the **hard-branch scheduler** and **per-branch autotuner**. These should reduce wasted rented time.

Fourth, prototype **projection MITM filters** and the **threshold full-center oracle**. These are more experimental, but they are where the next major pruning jump may come from.

The most important rule stays the same: any new verifier pruning must be exact, one-sided-safe, and tested against CPU/GPU differential cases. The report already warns not to sum projection distances, not to trust candidate-search scores as proof rules, and not to treat partial checkpoints as completed proofs.
