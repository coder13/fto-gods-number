# Depth-aware mixed-entry selection

Two disjoint panels each contain 1,024 source tokens from each of four
lists. Source tokens retain their original orientation. The panels
exclude the indices used in the earlier evenly spaced experiments.
The token sets were also checked for equality across panels and earlier
samples. The extraction hashes are in
[panels.sha](results/family-wave/mixed-holdout/panels.sha).

The full generator uses 128 variants. Greedy32 and degree24 use the
fixed zero-based selections in
[greedy32](family_wave_mixed_variants32.txt) and
[degree24](family_wave_mixed_variants_degree24.txt).
The depth-aware version uses all variants for source depth at most 12
and the selection only at depth 13. Each key is a distinct canonical
B block, with physical alignment checked by the generator. Mixed
receipts were independently replayed on the native and sticker models.
The zero-edge category is the generator's conditional baseline, not an
independent global proof.

| Method | Panel 0 blocks | Panel 1 blocks | Generation + mixed audit, seconds |
|---|---:|---:|---:|
| Full 128 | 63,336 | 62,268 | 63.53 / 40.93 |
| Greedy32 alone | 35,281 | 35,196 | 18.87 / 12.15 |
| Degree24 alone | 32,752 | 32,754 | 11.26 / 12.94 |
| All A-A plus greedy32 | 50,087 | 49,489 | 25.77 / 29.49 |
| Depth-aware greedy32 | 63,307 | 62,236 | 16.76 / 16.44 |
| Depth-aware degree24 | 63,295 | 62,220 | 26.12 / 20.19 |

The A-A hybrid has 86 distinct variants. Every selected key is in
the full set. Depth-aware greedy32 misses 29 / 32 full keys, including
12 / 21 zero-edge keys and 17 / 11 mixed keys. The corresponding
matched conditional pipeline overlaps 918 / 948 full mixed keys.
After subtracting that overlap the depth-aware greedy32 misses 16 / 11
mixed additions. This comparison uses the same source panels and the
reference B-centre grouping. Canonical receipt keys were checked
independently in receipt order.

Times include generation and independent mixed-receipt audit, including
each process's setup. They exclude compilation, extraction and the
separate matched-pipeline comparison, which took 5.64 / 5.86 seconds.
These are single sequential Mac CPU measurements, with substantial
timing variation. They do not establish an A40 rate or global coverage.
The full historical union and the formal transfer remain separate
obligations. No GPU rental was started.

The [summary](results/family-wave/mixed-holdout/summary.json) is reproduced
by running `python3 -B family_wave_mixed_compare.py results/family-wave/mixed-holdout`.
Large key, receipt and path files in that directory are gzip compressed.
The [generator](family_wave_mixed_sample.cpp) accepts
`WAVE_MIXED_VARIANTS`, `WAVE_MIXED_FULL_SHORT=1`,
`WAVE_MIXED_KEYS`, `WAVE_MIXED_CLASS` and
`WAVE_MIXED_RECEIPTS`. The
[extractor](family_wave_mixed_fresh.py) regenerates the source panels.
The [audit](family_wave_mixed_audit.cpp) replays each mixed receipt.

## Recovery trial

A further 16 variants were selected by frequency in the panel-0
missing-key witnesses. The resulting
[48-variant trial](family_wave_mixed_variants48_trial.txt) recovered
5 of the 32 missing panel-1 keys, with no lost or extra keys.
Its generation and mixed audit took 19.58 s versus 16.44 s for
depth-aware greedy32. This does not justify the larger selector yet.
The panel-0 [missing keys](results/family-wave/mixed-holdout/missing0.txt)
and [candidate variant options](results/family-wave/mixed-holdout/options0.txt)
are retained. Options are sufficient witnesses from the generator's
deduplicated entries, and may omit alternative witnesses.
