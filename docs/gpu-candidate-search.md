# GPU Candidate Search

## Goal

Candidate search tries to find states whose admissible heuristic and tie-break
fields look hard enough to justify expensive exact verification.

The current bottleneck is not raw random evaluation speed. It is finding
qualitatively better candidates that can survive depth-16/17 proof attempts.

## Modes

Useful modes:

```text
random --gpu-score-batch N
hill-climb --neighbors-per-step N --gpu-score-batch N
gpu-rank-walk --neighbors-per-step N --gpu-score-batch N
gpu-rank-beam --active-walks N --gpu-target-batch N
```

Current production preference:

```text
gpu-rank-beam
```

It keeps a population of active walks, expands each walk, scores rank mutations
on the GPU, CPU-scores smaller full-state projections for survivors, then keeps
the best active walks for the next step.

## Unique Beam Expansion

A one-ply append has only 14 legal children after excluding the current face.
Asking a parent for hundreds of one-move children creates duplicates.

`--beam-unique-moves` fixes that by generating each legal child at most once.

## Deeper Beam Expansion

`--beam-expand-depth 2` generates unique two-ply append sequences. This gives
each active walk up to:

```text
14 * 14 = 196 useful children
```

The implementation keeps the CUDA scorer API simple:

1. GPU mutates edge/bridge ranks through the first appended move.
2. GPU mutates and scores through the second appended move.
3. CPU materializes full states only for selected candidates.

Depth 3 is available experimentally:

```text
14^3 = 2744 possible unique children per active walk
```

Use it carefully on a display-attached GPU.

## Probe Gating

Current long-run probe gates:

```text
bridge >= 9
center >= 7
center_pair >= 6
```

These gates do not change proof correctness. They only decide whether a
candidate is worth spending verifier time on.

Existing proofs are reused only when the proof scramble matches the current
candidate and the proof is deep enough or found a solution.

## What To Watch

Good signs:

```text
beam_expand_depth=2
effective_beam_neighbors_per_step near the requested fanout, up to 196
gpu_rank_prefix_mutations increasing
candidate_gpu event=submit/done steady
best h=13 with improving bridge_pressure / center_pair
proof rows reaching proved_no_solution_through=17
```

If GPU timings are tiny and bursty, increase useful batch size with more active
walks or deeper beam expansion. If probes dominate wall time, optimize the
verifier. If candidates stall for many chunks, build stronger projections.

## Current Learning Question

The current run should answer whether the old beam was starved by shallow,
duplicate expansion. If 2-ply beam improves tie-break fields or produces a
depth-17 proof attempt, the search was under-exploring. If not, stronger PDBs or
new projections are the next high-leverage work.
