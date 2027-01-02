# Repeated-edge A40 benchmark, v2

The authorized A40 run completed and the pod was deleted with absence verified.
The receipt and raw evidence are in
`results/family-wave/repeated-edge-trial-v2/` relative to `lower/h200`.
The prior failed attempts remain in the v1 directory.

The isolated generator uses a deterministic word tie-break after row and site.
The six selected source hashes matched on macOS and Linux GCC 13. See
`source-cross-platform-v2.json` and `source-plan-v2.json`. The old generator
and its archived hashes remain unchanged.

## Results

Three predeclared pairs (0, 1, 38), full source lists. All three 100,000-token
CPU oracle controls passed. Serial, pipeline and warm unions agreed exactly.
Independent replay in both puzzle models verified all 24,937 distinct full-site
positions. Pair counts were 10,261, 5,372 and 9,304. The scoped body-6576
baseline had zero raw-key overlap. This is not a global or symmetry-closed
coverage increment.

| Stage | Serial | Pipeline | Warm |
| --- | ---: | ---: | ---: |
| Mode wall time | 40.383 s | 36.770 s | 11.942 s |
| Source generation wall | 26.661 s | 24.971 s | cached |
| GPU event total | 472.926 ms | 472.758 ms | 473.231 ms |
| Scan process wall | 2.898 s | 2.860 s | 2.782 s |
| Dual replay | 7.958 s | 8.297 s | 8.416 s |
| Export and dedup | 0.960 s | 1.228 s | 1.065 s |

Mode wall times exclude the initial compile (11.698 s) and oracle (7.691 s).
The observed pipeline improvement was 1.098× in this single run. Sampled GPU
utilization averaged 1.37%, peaked at 76%, and never reached 90% in the
100 ms samples. Peak sampled memory was 301 MiB. Short kernels and CPU-heavy
generation and verification limit this workload. These measurements do not
establish sustained GPU utilization or a whole-census runtime.

Dense stripes were frozen mask-merge controls only. They were not fresh GPU
searches. The 254.68-second rental included boot, transfer, evidence retrieval
and deletion. The quoted GPU rate was $0.59/hour. The elapsed-rate compute
estimate is $0.042, excluding storage or provider rounding.

## Reproduction and audit

From `lower/h200`, use a new output directory on a CUDA machine:

```sh
python3 -B repeated_edge/benchmark.py /tmp/fto-repeat-v2 \
  --cuda --pairs 0 1 38 --limit 0 --timeout 1200
python3 -B repeated_edge/audit_v2.py \
  results/family-wave/repeated-edge-trial-v2/evidence.tar.gz
```

The benchmark script does not provision hardware. `trial.py` is billable
and requires fresh authorization for any new rental. The audit checks raw
full-site keys, dual-model solution replay, masks and union hashes. It does
not prove that all possible positions have been searched.
