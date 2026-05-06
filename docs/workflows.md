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

Watch:

```text
best h / edge / bridge / bridge_pressure / center / center_pair
eval/sec
candidate_gpu submit/done events
gpu_rank_prefix_mutations
proof rows with proved_no_solution_through
```

## Basic Candidate-To-Proof Pipeline

```powershell
.\build\fto_find_candidates.exe --samples 5000 --scramble-length 35 --keep 10 --jsonl --candidates-out data\candidates\batch.jsonl
.\build\fto_extract_cases.exe --input data\candidates\batch.jsonl --out tests\cases\known_hard_batch.txt --kind lower
.\build\fto_verify_cases.exe --cases tests\cases\known_hard_batch.txt --jsonl --proof-out data\proofs\known_hard_batch.jsonl
.\build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
```

## Current 3050 Lower-Bound Campaign

This is the current restart shape for the `lower_bound_gpu_beam_3050_20260505_183244`
campaign after stopping previous runs:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\run_lower_bound_campaign_3050.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244 -ResumeExisting -StartChunk 58 -Chunks 288 -ActiveWalks 8192 -StepsPerChunk 100 -NeighborsPerStep 16 -GpuTargetBatch 1048576 -GpuPrefilterFactor 8 -GpuScoreBatch 1 -BeamUniqueMoves true -BeamExpandDepth 2 -KeepPerChunk 500 -ScrambleLength 80 -Seed 20260512 -ProgressEvery 100000 -SkipChunkVerify -ProbeEveryChunks 6 -ProbeTop 3 -ProbeStartDepth 16 -ProbeEndDepth 17 -ProbeGpuPrefixDepth 5 -ProbeGpuPrefixBatch 262144 -ProbeGpuRecursiveIda true -ProbeGpuRecursiveDepth 6 -ProbeGpuRecursiveBatch 65536 -ProbeMinBridgeH 9 -ProbeMinCenterH 7 -ProbeMinCenterPairH 6 -ProbeSkipExistingProofs true -NtfyTopic cailyn-sinclair-notifications -NtfyThreshold 16,17,18
```

Meaning:

- Search uses unique 2-ply GPU beam expansion.
- Per-chunk shallow verification is skipped.
- Periodic probes target depths 16 and 17 only for threshold-passing candidates.
- ntfy alerts fire on proof milestones.

## Probe Top Candidates Manually

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\probe_top_candidates.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244 -Top 3 -StartDepth 16 -EndDepth 17 -MinBridgeH 9 -MinCenterH 7 -MinCenterPairH 6 -SkipExistingProofs true
```

Add `-DryRun` to inspect which candidates would be probed without running the
verifier.

## Ntfy Proof Watcher

The campaign can send proof milestone alerts directly with `-NtfyTopic`. For an
already-running campaign, attach the watcher:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\watch_heuristic_ntfy.ps1 -RunName lower_bound_gpu_beam_3050_20260505_183244 -NtfyTopic cailyn-sinclair-notifications -Threshold 16,17,18
```

The watcher name is historical; these are proof milestone alerts, not heuristic
milestone alerts.
