# Optional ARM64 dual replay

`DualVerifier(chunk_size=2, reverse_physical=True, simd_reverse=True)`
selects the NEON implementation on ARM64. Other architectures use the
scalar implementation in the same source. The default verifier remains
unchanged. Native forward replay, physical reverse reconstruction and
the full 60-site projection check are retained. The inverse-generator
identities are checked before accepting records.

On the frozen stripe repeat archive, 10,261 distinct input rows passed.
The one-pass native process median was 8.27 ms scalar and 4.08 ms NEON
with two-move chunks. Repeating the same records 16 times gave 97.2 ms
and 27.4 ms respectively. Repetition adds no unique credit. A separate
Python queue, verification and exact full-state dedup benchmark measured
warm cycles of 22.75 ms scalar and 17.65 ms SIMD. Cold totals including
compilation were 0.736 s and 0.636 s. These are local ARM64 results.
The native SIMD permutations were also checked against scalar gathers
on every operation in the validation run, and 1,000 generated controls
passed independent dual replay. Invalid state, length and truncated-record
controls were rejected. GPU and complete global search performance remain
unmeasured.

Reproduce from the repository root using fresh output paths

```sh
python3 -B lower/h200/repeated_edge/simd_reverse_test.py
python3 -B lower/h200/repeated_edge/simd_reverse_bench.py lower/h200/results/global-checker-stripe-audit-v1/repeat.tsv.gz /private/tmp/fto-simd-new.json
python3 -B lower/h200/repeated_edge/simd_reverse_bench.py lower/h200/results/global-checker-stripe-audit-v1/repeat.tsv.gz /private/tmp/fto-simd-cold-new.json --passes 1
python3 -B lower/h200/repeated_edge/simd_replay_pipeline_bench.py lower/h200/results/global-checker-stripe-audit-v1/repeat.tsv.gz /private/tmp/fto-simd-pipeline-new.json
```
