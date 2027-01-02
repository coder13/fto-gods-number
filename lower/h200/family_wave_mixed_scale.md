# Scaling the interleaved held-out test

**Superseded for source-aligned comparisons.** The original mixed
generator inverted the source token moves. Its own solutions were
replayed successfully, but its inputs differed from the intended panel.
Use the corrected [aligned experiment](family_wave_mixed_aligned.md).

Using the [same four held-out lists](family_wave_mixed_interleaved.md),
we increased the sample to 1,024 evenly spaced tokens per list.
The samples at different sizes are evenly spaced independently and
are not nested.

| Measure | 256 per list | 1,024 per list |
|---|---:|---:|
| Entries | 131,072 | 524,288 |
| Distinct endpoints | 123,904 | 495,355 |
| Blocks touched | 107,502 | 429,683 |
| Zero-edge complete blocks | 7,982 | 36,034 |
| Additional mixed blocks | 7,583 | 30,001 |
| Additional triples | 0 | 0 |

The larger run took 36.23 seconds including setup and receipt writing.
The independent audit took 4.92 seconds. Both exclude compilation
and input preparation. The audit checks unique block keys, alignment,
the exact native offset condition and 33 full solving scrambles per
new block in the 72-sticker model. The probes include all 32
radius-ten misses. The subgroup distance table and universal transfer
remain external obligations for a formal proof.

[Run](results/family-wave/mixed1024/run.log) ·
[Audit](results/family-wave/mixed1024/audit.log) ·
[Receipts · local file](../../docs/research/local-data.tsv#L101) ·
[Alignment scrambles · local file](../../docs/research/local-data.tsv#L102)

The additional-block rate is about 729 per second including audit
for this panel. Each block contains 933,120 positions before symmetry
accounting. These are distinct within this run. Overlap with the full
historical conditional-centre pipeline and other panels remains unknown.
The test does not establish global coverage or GPU throughput.
No GPU rental was started.
