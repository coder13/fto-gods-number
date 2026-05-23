# Workflows

## Build And Test

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
.\build\fto_tests.exe
.\build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
```

CTest, when needed:

```powershell
& 'C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\ctest.exe' --test-dir build --output-on-failure
```

## Web Monitor

```powershell
python .\tools\fto_web_monitor.py --host 0.0.0.0 --port 8765
```

Facilitator VM one-command launcher (Linux):

```bash
tools/start_facilitator_servers.sh --batch-start 0 --batch-end 999999 --facilitator-port 8080 --monitor-port 8765
```

Watch:

```text
campaign status, completed chunks, probe cadence, and ntfy thresholds
candidate best h / edge / bridge / bridge_pressure / center / center_pair
orbit conflict score, best child h, escape moves, and macro usage
eval/sec and candidate_gpu submit/done events
chunk history with wall time, candidate time, proof time, and proof nodes
proof rows with proved_no_solution_through and the next certified-LB alert
```

## Basic Candidate-To-Proof Pipeline

```powershell
.\build\fto_find_candidates.exe --samples 5000 --scramble-length 35 --keep 10 --jsonl --candidates-out data\candidates\batch.jsonl
.\build\fto_extract_cases.exe --input data\candidates\batch.jsonl --out tests\cases\known_hard_batch.txt --kind lower
.\build\fto_verify_cases.exe --cases tests\cases\known_hard_batch.txt --jsonl --proof-out data\proofs\known_hard_batch.jsonl
.\build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
```

## Mine Edge-Neutral Macros

Generate short edge-neutral stabilizer macros:

```powershell
.\build\fto_mine_stabilizers.exe --max-depth 5 --per-edge-limit 8 --keep 500 --jsonl --out data\macros\edge_neutral_d5.jsonl
```

Start with `--max-depth 3` or `4` for a quick smoke. Depth 5 is the first more
interesting local run. Depth 6 can be much larger, so keep `--per-edge-limit`
bounded and use `--progress-every N`.

These macros are search operators, not verifier pruning rules.

Use mined macros in a candidate run:

```powershell
.\build\fto_find_candidates.exe --mode hill-climb --samples 1000 --restarts 20 --steps 50 --neighbors-per-step 8 --scramble-length 80 --keep 50 --macro-file data\macros\edge_neutral_d5.jsonl --macro-mutation-rate 5 --orbit-conflict-scoring --jsonl --candidates-out data\candidates\macro_trial.jsonl
```

For the 3050 campaign wrapper, add:

```powershell
-MacroFile data\macros\edge_neutral_d5.jsonl -MacroMutationRate 5
```

## Current 3050 Lower-Bound Campaign

This is the current restart shape for the `lower_bound_gpu_beam_3050_20260505_183244`
campaign after stopping previous runs:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\run_lower_bound_campaign_3050.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244 -ResumeExisting -StartChunk 58 -Chunks 288 -ActiveWalks 8192 -StepsPerChunk 100 -NeighborsPerStep 16 -GpuTargetBatch 1048576 -GpuPrefilterFactor 8 -GpuScoreBatch 1 -BeamUniqueMoves true -BeamExpandDepth 2 -KeepPerChunk 500 -ScrambleLength 80 -Seed 20260512 -ProgressEvery 100000 -SkipChunkVerify -ProbeEveryChunks 6 -ProbeTop 3 -ProbeStartDepth 16 -ProbeEndDepth 17 -ProbeGpuPrefixDepth 5 -ProbeGpuPrefixBatch 262144 -ProbeGpuRecursiveIda true -ProbeGpuRecursiveDepth 12 -ProbeGpuRecursiveBatch 262144 -ProbeMinBridgeH 9 -ProbeMinCenterH 7 -ProbeMinCenterPairH 6 -ProbeSkipExistingProofs true -NtfyTopic cailyn-sinclair-notifications -NtfyThreshold 16,17,18
```

Meaning:

- Search uses unique 2-ply GPU beam expansion.
- Candidate ordering uses orbit conflict scoring by default in the campaign
  wrapper. Pass `-OrbitConflictScoring false` to disable that extra CPU-side
  telemetry if throughput drops too far.
- Per-chunk shallow verification is skipped.
- Periodic probes target depths 16 and 17 only for threshold-passing candidates.
- Probe scripts can also gate on `-MinOrbitConflictScore` and
  `-MaxOrbitEscapeMoves` after enough conflict-scored chunks exist.
- ntfy alerts fire on proof milestones.

## Probe Top Candidates Manually

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\probe_top_candidates.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244 -Top 3 -StartDepth 16 -EndDepth 17 -MinBridgeH 9 -MinCenterH 7 -MinCenterPairH 6 -SkipExistingProofs true
```

Add `-DryRun` to inspect which candidates would be probed without running the
verifier.

## Verifier Benchmark

Use this before and after verifier changes so speedups are measured against the
same cases and proof mode. The benchmark writes JSONL rows under
`data\benchmarks\` with wall time, verifier-reported case time, node counts,
nodes/sec, GPU prefix time, and GPU recursive IDA stats.

Quick smoke benchmark:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\benchmark_verify.ps1 -CasePath tests\cases\shallow_cases.txt -Profile cpu,gpu-recursive -Iterations 1 -GpuPrefixDepth 1 -GpuPrefixBatch 4096 -GpuRecursiveDepth 2 -GpuRecursiveBatch 4096
```

Real verifier regression benchmark for the current probe shape:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\benchmark_verify.ps1 -CasePath tests\cases\parallel_3050_bridge8_20260505_top01_lower16.txt -Profile cpu,gpu-prefix,gpu-recursive -Iterations 1 -GpuPrefixDepth 5 -GpuPrefixBatch 262144 -GpuRecursiveDepth 12 -GpuRecursiveBatch 262144
```

For expensive cases, compare `gpu-recursive` only:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\benchmark_verify.ps1 -CasePath tests\cases\parallel_3050_bridge8_20260505_top01_lower17.txt -Profile gpu-recursive -Iterations 1 -GpuPrefixDepth 5 -GpuPrefixBatch 262144 -GpuRecursiveDepth 12 -GpuRecursiveBatch 262144
```

For lower22-shaped benchmarks, use bounded active survivors so the benchmark
cannot accidentally become the full proof. A partial row is expected and should
not contain `proved_no_solution_through=21`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\benchmark_verify.ps1 -CasePath tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt -Profile gpu-recursive -Iterations 1 -RunName bounded_lower22_p5_d12_4surv_legacy_auto_ckpt -GpuPrefixDepth 5 -GpuPrefixBatch 262144 -GpuRecursiveDepth 12 -GpuRecursiveBatch 262144 -MaxActiveSurvivors 4 -StartDepth 21 -AssumeNoSolutionThrough 20 -GpuLegacyHeuristic
```

Use `-CheckpointSurvivors 1` only for resume smoke tests. It forces finer
durability but slowed the current four-survivor lower22-shaped sample. The
production proof should use the automatic checkpoint cadence unless a fresh
benchmark says otherwise.

The current lower22-shaped benchmark winner on the RTX 3050 is:

```text
prefix 5, recursive 12, recursive batch 262144, legacy GPU heuristic,
automatic checkpoint cadence
```

For target-depth-20/lower-21 experiments, depth 14 is available but should be
benchmarked deliberately:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\benchmark_verify.ps1 -CasePath tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower18.txt -Profile gpu-recursive -Iterations 1 -GpuPrefixDepth 5 -GpuPrefixBatch 262144 -GpuRecursiveDepth 14 -GpuRecursiveBatch 262144
```

The completed lower-21 verifier run used standard default PDB locations and the
legacy GPU suffix heuristic:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command ".\build\fto_verify_cases.exe --cases tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt --jsonl --proof-out data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl --start-depth 20 --assume-no-solution-through 19 --gpu-prefix-depth 5 --gpu-prefix-batch 262144 --gpu-recursive-ida --gpu-recursive-depth 12 --gpu-recursive-batch 262144 --gpu-legacy-heuristic"
```

Result:

```text
status: ok
proved_no_solution_through: 20
certified lower bound: 21
nodes: 31,500,033,706,264
time_ms: 177,026,470
gpu_ida_node_percent: 39.4772
```

Do not overwrite this proof path with an experiment. Use a new proof filename
for lower22 or benchmark runs.

Direct lower-22 proof shape, after the lower22 case file has been derived and
the readiness checklist has been satisfied:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command ".\build\fto_verify_cases.exe --cases tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt --jsonl --proof-out data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.jsonl --start-depth 21 --assume-no-solution-through 20 --gpu-prefix-depth 5 --gpu-prefix-batch 262144 --gpu-recursive-ida --gpu-recursive-depth 12 --gpu-recursive-batch 262144 --gpu-legacy-heuristic"
```

The most useful comparisons are:

- `wall_ms`: end-to-end elapsed time, including table setup and CUDA setup.
- `case_time_ms`: sum of verifier per-case timings from the proof report.
- `nodes_per_wall_second`: whole-run throughput.
- `gpu_ida_nodes` and `gpu_ida_ms`: how much work reached GPU recursive IDA.
- `gpu_ida_node_percent`: percent of verifier nodes handled by GPU recursive IDA.
- `gpu_ida_queue_wait_ms`: time CPU still had to wait for an in-flight GPU batch;
  lower is better after queue overlap.
- `failed`: must stay zero.
- `*.branches.jsonl`: branch ledger rows for completed active-depth survivor
  ranges. These are audit/progress records; the compact checkpoint sidecar is
  still what current resume uses.

## Ntfy Proof Watcher

The campaign can send proof milestone alerts directly with `-NtfyTopic`. For an
already-running campaign, attach the watcher:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\watch_heuristic_ntfy.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244 -NtfyTopic cailyn-sinclair-notifications -Threshold 16,17,18
```

For the direct lower22 verifier proof path, include threshold `22`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\watch_heuristic_ntfy.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244_top01 -NtfyTopic cailyn-sinclair-notifications -Threshold 22
```

The watcher name is historical; these are proof milestone alerts, not heuristic
milestone alerts.
