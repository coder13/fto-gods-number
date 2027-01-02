# Batched dual-model replay

The positive certificate verifier now accepts batches through `DualVerifier`
in `dual_replay.py`. It compiles a native checker once, writes compact
records, and checks every submitted scramble before the pair is exported.
`benchmark.verify_pair(..., dual=verifier)` uses this path. The default
remains the Python verifier. Reset is permitted only after a successful
batch. Both paths check the native 60-site endpoint and independently
reconstruct and replay the physical 72-sticker state.

## Measurements

The frozen v2 serial hit streams for pairs 0, 1 and 38 yielded identical
witness exports and identical full-site unions of 24,937 positions in all
eight runs. The following are medians of two order-reversed CPU trials,
including path reconstruction, dual checks, export and raw-key union.
Native compilation and table construction are excluded from the medians.

| Variant | Seconds |
| --- | ---: |
| Python | 13.04 |
| Python with cached permutation getters | 9.59 |
| Native batch | 10.88 |
| Native batch with cached permutation getters | 6.22 |

The combined change was 2.10× faster on this stage. The native verifier
setup took the time recorded in the report. CPU load varied substantially
between trials. The cached getter optimization is scoped to the serial
benchmark using the existing `fast` context. It has not been integrated
into a concurrent production pipeline.

The isolated native verifier took 0.096–0.137 s versus 1.99–2.06 s for
Python on 24,937 archived witnesses. A separate control tested 192
single-turn/frame combinations and 1,000 seeded scrambles against Python.
Corrupted native states and an independently corrupted physical move
table were rejected. The isolated speed ratio does not apply to total
runtime. Generation and GPU scanning were excluded from these tests.
No additional positions or global coverage are credited. The 720 A40-hour
goal remains unverified.

Reproduce with fresh output paths from the repository root.

```sh
P=lower/h200/repeated_edge
A=lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz
python3 -B "$P/dual_replay_test.py"
python3 -B "$P/dual_replay_bench.py" "$A" /tmp/fto-dual-isolated.json
python3 -B "$P/dual_replay_pipeline_bench.py" "$A" /tmp/fto-dual-pipeline.json
```

Reports are in `lower/h200/results/family-wave/dual-replay-*-v10.json`.
The pipeline benchmark validates byte-identical decompressed witness
exports across modes. These are positive certificates only.
