# Source-aligned mixed-edge experiment

**Overlap correction.** The adapter also needed to partition by B-centre
row. Use [the monotonicity-checked results](family_wave_mixed_monotone.md)
for overlap counts. The source-aligned generator and solve audit remain valid.

An orientation error in the initial sample inverted the source moves.
The corrected generator now reconstructs the same starts as the
original pipeline before removing the last two turns and substituting
A-A or B-A extensions. Earlier overlap counts are superseded.

On four held-out lists, 1,024 evenly spaced tokens per list gave
524,288 entries and 495,355 distinct endpoints. The zero-edge and
short-entry baseline completed 36,042 blocks. Mixed-edge pairs added
29,988 distinct blocks before comparison with the conditional pipeline.

The [reference overlap adapter](family_wave_mixed_overlap.cpp) ran the
conditional pipeline on the same selected source tokens. It found
**906 overlaps**, leaving **29,082 additional blocks** relative to that
matched subset. This does not subtract the full historical panel or
other searches. The faster overlap adapter is currently incorrect and
must not be used for credit.

The [run](results/family-wave/mixed-aligned/run.log) took 32.97 s,
the [audit](results/family-wave/mixed-aligned/audit.log) 4.68 s and
the [reference comparison](results/family-wave/mixed-aligned/overlap.log)
11.12 s on the Mac. These times include setup, exclude compilation
and input extraction, and do not predict GPU speed.

The [receipts · local file](../../docs/research/local-data.tsv#L82) and
[alignment scrambles · local file](../../docs/research/local-data.tsv#L83)
passed the native audit, including 33 full solving scrambles per block
on the 72-sticker model. The native subgroup census and universal
transfer remain external proof obligations. No GPU rental was started.
