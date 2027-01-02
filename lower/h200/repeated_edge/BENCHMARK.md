# Repeated-edge benchmark protocol

## Scope

This is a CPU evidence producer and an A40 benchmark design. No GPU execution or
GPU throughput is claimed. The 48 pairs were selected by shared edge before
examining solution hits. Pair 0 is a regression, and pairs 1–47 are held-out
with respect to that regression. They are not independent samples of global
space. Each pair has 4,096 seeded balanced centre bodies and 11,520 corner
assignments. Pair 0 uses the original seed. These are legal product-coordinate
assumptions, as in the project model.

## Reproduce the CPU evidence

From `lower/h200` in the project checkout,

```sh
clang++ -O3 -std=c++17 repeated_edge/scan.cpp -o /tmp/fto-repeat-scan
python3 -B repeated_edge/producer.py --output /tmp/fto-repeat-new --binary /tmp/fto-repeat-scan
python3 -B repeated_edge/audit.py /tmp/fto-repeat-new \
  --baseline results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz
```

Use a new output directory. The runner reads the archived `gID.right` files
from `data/family-wave/strip/gpu/pipeline` and checks their SHA-256 against
plan.json. Pass `--source` to use another directory. The generator control in
source-generation-control.json measures two regenerated lists including shared
setup. The scan timings themselves use already generated lists and do not
include that cost. Each pair has the body bytes, two little-endian corner
bitmasks, replayed solution rows, source IDs and tokens, and stage times.
The producer checks each retained solution in both models via `extend23.check`.
The audit checks the exported native replay, key/mask consistency, order
independence and raw full-site overlap. The supplied baseline covers only body
6576. It is not a global novelty ledger. Symmetry-closed novelty requires the
separate Global Search audit.

## Proposed single-A40 experiment

Obtain fresh explicit authorization before provisioning. Use one Secure A40,
a guarded controller and a hard wall-clock cap including boot and verified
deletion. Preflight compilation and CPU oracle first. Require the same frozen
plan and hashes, then freeze all target masks before looking at GPU results.
Do not upload credentials or unrelated files. The following are design
requirements for a GPU implementation, which has not yet been built or tested.

1. Compare a serial baseline with a bounded producer/consumer implementation on
   identical inputs and one fixed CPU-thread budget. Generate each distinct
   source once with the existing `family_wave_free_paths` generator. Charge
   model/table construction, compilation, source generation, hashing, all
   transfers, GPU work, both-model replay, full-site deduplication, output
   persistence and final audit. Report cold and warm runs separately. Include
   remote transfer bytes and host/device timings. Start the end-to-end clock
   before setup and stop after verified output is durable.
2. Port the exact scanner to CUDA. Each token reconstructs its framed state,
   applies the lane turn and trits, probes the exact centre key and checks
   candidate corner actions. Emit (source, token, body, core) candidates.
   Compare candidate sets against the CPU scanner. Use counted output buffers
   with overflow detection and retry; never silently truncate. Chunk token
   input and double-buffer transfers. Separate GPU event times from wall time.
3. Keep CPU generation and replay/dedup workers bounded. Route each result
   through the same folding and physical replay as producer.py. Retain complete
   60-site keys and source provenance. Merge with an immutable baseline, and
   count union bits once even across opposite lists and reruns. Export the
   masks and witnesses and independently check them. Report exact-site and
   symmetry-closed overlap separately, with the baseline digest.
4. Run pair 0 as a correctness control, then the 47 held-out pairs in the
   frozen order. Report per-list marginal gains, body gap distributions,
   complete bodies, forward/reverse union equality and repeat gain zero.
   Include a deliberate identical-list replay for high-overlap behavior.
   Also select dense stripe and previously worked batches before execution,
   using the independently specified `coverage/STRIPES.md` schedule and
   frozen prior ledgers. Report blind and deliberately dense panels separately.
   This CPU pilot has no complete dense stripe and cannot predict its yield.
5. Sample utilization and memory with nvidia-smi at 100 ms. Report mean,
   peak, fraction above 90%, device busy intervals, CPU time, wall time,
   queue stalls, peak host RAM and VRAM, and actual bytes transferred. If
   utilization is low, report it. Do not inflate useful coverage by repeating
   work to raise utilization. Warm repeats measure throughput only.
6. Score unique newly verified positions per end-to-end second and per
   GPU-hour, with setup and source costs charged once per distinct source.
   Report held-out marginal yield, not just cumulative hits. Compare serial
   and pipeline totals and all output keys. Do not extrapolate a sparse
   panel to a full census without accounting for recurring edges, overlap,
   dense tails and scheduling. Stop if correctness differs or the budget
   cap is reached; verify pod deletion.

No rental is authorized by this document. The old GPU pipeline operates on a
different workload and cannot supply a repeated-edge speedup measurement.

## Frozen result

The 48-pair CPU run is in
`results/family-wave/repeated-edge-v1`. The first pair reproduced 4,682 and
5,579 solutions. The other 47 contributed 491,975 pair-union positions,
with 27 within-pair overlaps. Across all pairs the exact raw-site union was
502,236, with zero exact-site overlap against the 8,691-position body-only
baseline. No body closed. These are not symmetry-closed global gains.

Summed per-pair wall time was 1,255.38 s, of which 1,103.21 s was native
scanning and 147.90 s verification/export. These times use archived source
lists and exclude original generation and interpreter startup. The separate
two-list generation control includes 13.29 s of shared setup in 16.46 s total
while the scan was running. The manifest hashes every frozen artifact.

## Runnable preflight and trial status

`benchmark.py` compiles the reference, portable replay scanner and generator.
With `--cuda` it also compiles the CUDA scanner. The scanner reuses the
existing pipeline's token replay primitives and implements the repeated-edge
join. The benchmark checks fixed 100,000-token prefixes against the independent
native scanner before timing. It measures serial and bounded concurrent runs,
then a warm run with cached source lists. Each retained solution is checked in
both models, and exact full-site union, reverse order and repeat are checked.
Dense stripe masks are merged as a separate CPU control. They do not measure
GPU search on a dense stripe. Source generation is charged unless `--archived`
is used for CPU-only development.

```sh
python3 -B repeated_edge/benchmark.py /tmp/fto-cpu-test \
  --pairs 0 1 38 --limit 1000000 --archived /path/to/archived/lists
```

The CPU preflight report is in `cpu-preflight-report.json`. Its source lists
were archived, so generation is excluded. The 1M-token prefix is a subsample
and is not a global coverage forecast. The CUDA scanner was compiled on the
A40 with nvcc, and LLVM separately produced sm_86 PTX locally. No valid GPU
timing was obtained. The first authorized pod failed its readiness probe and
was deleted. The sequential retry reached compilation, then rejected a
regenerated source list because its SHA-256 differed from the frozen archive.
Both deletions were verified. See
`results/family-wave/repeated-edge-trial-v1` for receipts and failure evidence.

The archive is built with `package.py` using an explicit allow-list. The
billable `trial.py` controller requires separate authorization for any new
pod. The observed generator mismatch must be resolved and tested across
platforms before another trial. No new global coverage is credited here.
