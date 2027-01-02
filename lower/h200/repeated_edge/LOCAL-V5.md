# Shared-source CPU scan and parallel replay

The 48 frozen repeated-edge pairs require 96 bank jobs but only 12 source
lists. `scan_grouped.cpp` reads each source once, shares token decoding and
site values across its jobs, and verifies all chunk inverse permutations
at setup. It retains the legacy full-site matching and outputs the same
sorted hit rows. The existing per-bank scanner is the oracle. No GPU
kernel was changed or benchmarked here.

On 100,000 tokens per source, the initial grouped implementation took
6.37 s versus 11.34 s for legacy. The final implementation moved inverse
permutation checks to setup, and took 6.47 s versus 11.07 s in reversed
order. These small timings do not establish a further improvement.

On 1 million tokens per source, grouped scanning took 56.31 s versus
96.16 s for legacy, including scanner startup and output sorting. This
was one paired run on the local CPU, with source generation excluded.
Source hash checking and staging took 1.03 s and 2.23 s. Every hit file
matched byte-for-byte. Dual-model replay produced 25,595 distinct
classes, all already present in the frozen v1 inventory. There is zero
new coverage relative to that inventory.

On these same receipts, parallel replay with one worker took 6.60 and
5.91 s, two workers 3.89 and 4.09 s, four workers 2.77 and 3.08 s.
The alternating runs include process startup, replay, exports and union
deduplication. Per-pair witness and mask hashes matched in every run.
These are local CPU results. A GPU implementation and actual end-to-end
generation, transfer and device timing would require a new benchmark.
No A40-hours saving or global feasibility is established.

Reports are in `lower/h200/results/family-wave/grouped-cpu-v4/`.
Reproduce with fresh absolute output directories from the repository root

```sh
P=lower/h200/repeated_edge
python3 -B "$P/grouped_bench.py" /tmp/fto-grouped-new --limit 1000000
python3 -B "$P/grouped_verify.py" /tmp/fto-grouped-new \
  lower/h200/results/family-wave/repeated-edge-v1 /tmp/fto-grouped-replay.json
python3 -B "$P/parallel_verify_bench.py" /tmp/fto-grouped-new /tmp/fto-verify-new
```

Set FTO_GROUP_FIRST=1 to reverse the scanner ordering. The local source
lists referenced by plan.json must be present. The benchmark checks their
hashes before truncation. Full lists can be selected with --limit 0,
which increases runtime and disk requirements considerably.
