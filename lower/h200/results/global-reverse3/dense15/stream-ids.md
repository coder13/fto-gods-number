# Sparse first-hit references

Run python3 -B global_checker_stream_ids.py PATH/directed-validation/eight
from lower/h200 on Apple ARM64 with the external frozen files (required).
The adapter pins update.cpp and compiles a temporary variant. It reads
combined.in, combined-corners.in, combined-jobs.tsv, prior.bin and
../stream/exact.tsv. Only the first 1024 jobs and first 4096 palette
rows are tested. Both variants use immediate writes and a row filter.
These are not timings of the original prefetch implementation.

One ordinal per generated product, incremented in the original longest-run
order. Save only first hits as two little-endian uint32 values (slot,
ordinal). Ordinals are local to this bounded scan. Per-job cumulative
product counts allow binary search and re-walking only one job, skipping
whole inner loops by their lengths. A production archive must persist the
job boundaries (8192 bytes here), inputs, scanner order/version and hashes.
Reset before uint32 overflow and pin a bank identifier per chunk.

Six alternating passes, each 94,214,759 products. Mask-only median 1.04438s,
with buffered file write 1.01166s. Earlier trial 1.00311s vs 1.03626s.
Timing noise exceeds the apparent gain. All masks identical. All 6722
records (53776 bytes) read back and checked for exact prior-mask difference.
130 evenly spaced records decoded in 9.34ms and independently checked in
9.79ms for corner, edge, both palettes and dual physical replay.
Native process 6.454s including setup and six passes, excluding compilation,
input generation and Python checks. No fsync or full-scale storage test.
The sampled replay is not a proof of all 6722. Existing hits only.

Opening 0 previously counted 1,315,721,226 products, hence 31 local bits
are sufficient there, versus 33 for the trit grammar. No inference about
other banks without their counts. Sparse records suit late banks. At
more than half occupancy per bank a dense uint32 array costs less than
these pairs. No GPU or global coverage credit.
