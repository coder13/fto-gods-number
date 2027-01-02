# Sharing token reconstruction across jobs

The experimental scanner reconstructs the 36 edge and centre values of
each source token once. Jobs sharing that source read the reconstructed
values. The centre cache variant also reuses values while checking corner
actions. The original scanner remains available.

The CPU comparison used eight pairs, including repeated source 44438.
Every output hash matched across the original, cached and pooled variants.
Median batch scan time was 2.294 s for the original, 1.095 s for the centre
cache and 0.950 s for pooled reconstruction. Setup and compilation are
reported separately. The source prefixes are bounded and the panel is
selected for reuse. CUDA compilation and performance remain unverified.
The GPU variant needs an additional 36 MiB for a full token window.

Reproduce with the frozen evidence archive and a checkout containing the
pinned source lists.

```sh
python3 -B lower/h200/repeated_edge/cached_scan_bench.py \
  lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz \
  /tmp/fto-pooled-scan.json --shared
```

## End-to-end CPU control

The optional pipeline comparison includes scanning, dual-model replay,
export and exact raw-key union. On the same eight selected pairs, 100,000
prefix tokens per bank plus archived hit tokens, the three-round median
was 2.407 s for the original batch scanner, 1.416 s for the centre cache,
and 1.444 s for pooled reconstruction. All variants produced identical
exports and 473 distinct positions on this fixture. Setup is separate.
The pooled variant showed no end-to-end improvement over the simpler
centre cache in this test. No global coverage or GPU speedup is inferred.

```sh
python3 -B lower/h200/repeated_edge/cached_scan_bench.py \
  lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz \
  /tmp/fto-pooled-pipeline.json --shared --pipeline
```
