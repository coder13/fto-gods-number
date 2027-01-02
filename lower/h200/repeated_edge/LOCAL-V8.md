# Batched scanner preflight

The new scanner groups jobs by the exact token-file path. It reads and, in
the CUDA path, uploads each token window once for all jobs using it. It
reuses immutable move, frame, core and replay tables after checking the
input header. Varying banks are uploaded once per job per window. Groups
are limited to 32 jobs to bound prepared-input memory. Each manifest row
contains input path, bank number, token path and output path, separated by
tabs. Output is the original scanner's sorted hit format.

## Measured CPU control

The test uses the approved million-token prefixes of 248862 and 99549,
both banks, three alternating serial/batch trials. Four outputs matched
the original scanner byte for byte; bank zero also matched the frozen
CPU oracle. A changed immutable header was rejected. Median serial time
was 3.603 s and batch time 3.302 s, a 1.09× improvement on this machine.
The first trial includes cold process startup. No GPU was rented for this
experiment. The CUDA path has not been compiled or measured, so no GPU
speedup or new coverage is credited.

Reproduce with a fresh report path:

```sh
python3 -B lower/h200/repeated_edge/bench_scan_batch.py \
  /path/to/fto-gpu-compare-v2.tar.xz /tmp/scan-batch-report.json
```

The test compiles both CPU paths and checks the original scanner against
the included oracle. The archive is built by build_gpu_compare.py. A
CUDA compiler and a separately authorized GPU would be needed to validate
the device path and measure transfer savings. This is a scanner test,
not an end-to-end producer, replay and global union measurement.

## Feasibility

The research review's conservative partial-credit volume estimate was
127.51 days at the measured 21.677 s panel rate, or 4.25 times the
30-day allowance. Even the deliberately generous all-touched-slots
ceiling was 125.80 days. These are conditional volume equivalents,
not a schedule or evidence that all positions can be reached. The
new CPU-only 1.09× result cannot be applied to that whole pipeline.
The unresolved requirements include globally complete target scheduling,
fresh yield after full-site union, coverage beyond the restricted
entry language, efficient completion of residual holes, and a kernel
checked linkage to the physical puzzle. The 720 A40-hour target remains
unproved.

## Held-out centre-panel pipeline

The follow-up uses real pairs 0, 1 and 38 with a new centre seed
(offset 1,000,000), 100,000 archived tokens per source, and both banks.
This is held out in centre selection only. It reuses the source IDs.
Both modes produced the same 151 dual-replayed positions and union hash.
Serial took 1.135 s and batch 1.092 s in one CPU trial, excluding
compilation and source generation. Reading and checking the source
prefixes took another 0.379 s. The small timing difference is noisy.

Full 576-action canonicalization and comparison against the 502,263
original rows plus the three supplied historical inventories found
151 classes absent from those inventories. The three panels retain
47,185,890, 47,185,840 and 47,185,879 unfilled slots respectively.
No body was completed. This is scoped novelty, not a global increment.

Evidence is in `../results/family-wave/batch-heldout-v1/`. The
canonical file contains position, stabilizer and replayable solution.
The pair files retain source token and corner provenance. To reproduce:

```sh
P=lower/h200/repeated_edge
D=lower/h200/results/family-wave
python3 -B "$P/bench_batch_pipeline.py" /tmp/heldout.json \
  --tokens 100000 --seed-offset 1000000 --evidence /tmp/heldout-evidence
python3 -B "$P/audit_pooled_novelty.py" /tmp/heldout-evidence/canonical.tsv.gz \
  "$D/repeated-edge-v1" --prior "$D/inverse-inventory-v3/witnesses.tsv.gz" \
  --prior "$D/scramble-orbit-v1/witnesses.tsv.gz" \
  --prior "$D/scramble-extend-v1/witnesses.tsv.gz"
```

The batch scanner and pipeline are positive-search tools. These tests
supply no exclusion of the remaining positions and no global coverage
schedule. There is no basis to extrapolate the CPU timing to A40 hours.
