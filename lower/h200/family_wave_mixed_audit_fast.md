# Physical permutation replay experiment

The [fast audit](family_wave_mixed_audit_fast.cpp) preserves the original
33 physical probes per mixed receipt. It builds the actual 72-site
permutation for each B action from the BFS parent moves, checks its
projection against the native action, and stores the inverse permutation.
Each probe applies the composed physical permutations and checks the final
72-sticker goal. The original audit remains the reference. Query mode
continues to use its explicit move-by-move replay.

On the two [depth-aware panels](family_wave_mixed_holdout.md), both audits
accepted 30,229 and 30,318 mixed receipts and emitted byte-identical route
files. Two order-reversed timing rounds gave slow times of
5.25, 4.99, 5.85 and 5.18 seconds, and fast times of
3.31, 3.41, 4.12 and 3.62 seconds. A separate run measured
176,816,128 bytes peak resident memory for the original and
308,674,560 bytes for the fast audit on panel 0. Both rejected the tested
invalid variant, alignment and token.

This is a CPU implementation experiment. It does not expand coverage,
replace the formal transfer proof, or establish a GPU rate. No rental
was started.

## Generator checks

The generator can optionally set `WAVE_MIXED_SYMBOLIC=1` to replace
per-variant physical projection checks with a move-level commutation
check over every possible sticker value. The source-state check remains.
Both panels produced byte-identical receipts and keys. Timings were
11.42 / 10.67 s for the original checks and 10.87 / 10.85 s for the
symbolic check. The small change does not justify enabling it by default.
A hash-table bucket experiment also produced identical outputs and
showed no measurable improvement, so it was removed.
