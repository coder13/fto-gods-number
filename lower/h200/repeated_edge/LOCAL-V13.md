# Composed replay experiments

The optional `--chunk-play` path composes three native turns per gather
while reconstructing candidate witnesses. It retains the same independent
dual-model checks. The implementation passes the function directly to the
pair verifier, so concurrent workers do not share a modified global function.

On the three frozen v2 pairs, three alternating rounds gave median replay,
export and raw-union times of 3.741 s for scalar reconstruction, 2.696 s
for chunked reconstruction and 2.464 s for chunked reconstruction plus
chunked native dual verification. All 24,937 positions, exported witness
digests and union hashes matched. Each variant also passed 768 random
native composition controls. These timings exclude source generation and
GPU scanning. Local CPU contention was uncontrolled, so the optional flag
remains off by default.

The standalone native verifier also passed all 502,263 saved v1 rows,
including duplicate occurrences, with both native and geometric replay.
Its median process times were 0.865 s for scalar and 0.360 s for three-turn
chunks, including chunk table construction. Three malformed records were
rejected by every variant. The v1 input directory was local and its
aggregate digest is recorded in the report. The v2 archive is tracked.

The CPU verifier is optional through `DualVerifier(3)`. Neither experiment
adds coverage or establishes a GPU speedup. Full generation, scanning and
global deduplication costs still have to be measured together.

Reproduce from the repository root with fresh output paths.

```sh
A=lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz
python3 -B lower/h200/repeated_edge/chunk_pipeline_bench.py "$A" /tmp/chunk-pipeline.json
python3 -B lower/h200/repeated_edge/chunk_replay_bench.py "$A" /tmp/chunk-replay.json
```
