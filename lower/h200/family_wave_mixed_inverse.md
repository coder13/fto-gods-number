# Inverting verified scrambles and propagating their coverage

This experiment tests a positive-only extension of the
[joint A/B panel](family_wave_mixed_cross_panel.md). The input is the
same 11,580 canonical bodies and the 71 bodies passing its loose
sum-of-side-coverage bound. No state is declared hard from a failed
search.

A solution taking a state x to a solved frame yields a physical
permutation of the solved colours. Reversing and inverting its turns
solves that new state. We transport it to a destination body using a
checked move symmetry, deduplicate by the actual destination corner,
and replay the resulting scramble. The destination lookup uses a
64-bit hash followed by full body equality. The resulting rows are
positive evidence only.

## Results

| Stage | New rows | Changed bodies | CPU wall time |
|---|---:|---:|---:|
| First solution per source | 3,160 | 94 | 10.79 s |
| First and last solution on each side | 4,331 | 104 | 25.22 s |
| Checkerboard expansion of those rows | 15,578 | 435 | 66.19 s |

The first two stages transfer from 71 sources to all 11,580 destinations.
The expanded stage covers all 1,000 bodies whose source cells changed.
Its 15,578 rows include the 4,331 inverse rows and 11,247 additional
rows. No new body became complete. All 15,578 paths passed independent
replay in the 60-site and 72-sticker models.

A second generation tested 180 bodies selected from the capacity
panel, the 64 largest first-generation gains, and 64 other affected
bodies in deterministic hash order, with overlaps removed. It took
23.69 seconds and returned 8,524 positive rows. Of these, 8,391 were
already present on those bodies. The marginal gain was 133 rows on
three bodies, with no new completion. All 8,524 paths passed dual-model
replay. This is a bounded comparison and gives no basis for scaling
the iterative policy to the global census.

## Reproduction

The programs use the same generated model, original ledger and body
files as the joint panel. Compile with C++17 and optimization, supply
the model on standard input, and use the saved key lists in their
original order. The inverse stage writes a compact index of changed
bodies and a witness file indexed by the full key list. The expansion
stage takes the full key list, compact inverse index and inverse
witnesses. The second generation takes the full key list, capacity
key list and first expansion witnesses.

[Programs](family_wave_mixed_inverse_choices.cpp) ·
[Expansion](family_wave_mixed_inverse_expand.cpp) ·
[Second generation](family_wave_mixed_inverse_round2.cpp) ·
[Independent expansion verifier](family_wave_mixed_expand_verify.py) ·
[Evidence](results/family-wave/mixed-inverse/)

The compressed evidence contains the key lists, indices, paths,
selection and timing logs. SHA-256 of the uncompressed expansion
witnesses is e01dd6897c70302de3f9f6c45d9510f60976c3ee3ddce334b60d3ede3f3f67c9.
SHA-256 of the second-generation witnesses is
218879d0c14828a25be80c3e21178d342777ac0eb2d23488fea6059eb3e9f8e0.

No GPU was rented. No full-family gain or global proof credit is
claimed. The selected source witnesses and the existing checkerboard
policy limit the result.
