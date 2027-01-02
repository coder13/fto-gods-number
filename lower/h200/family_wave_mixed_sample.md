# Testing mixed-edge matches on real entries

The sample program was subsequently extended to test interleaved
entries. See [the current experiment](family_wave_mixed_interleaved.md)
for its procedure and results. The original fixed-edge sample below
used an earlier version of the program.

The [sample program](family_wave_mixed_sample.cpp) takes 8,192 evenly
spaced tokens from each supplied frozen panel list, adds all eight A-face
extensions to depth-13 tokens and aligns each endpoint to its smallest
B-orbit representative. It keeps the full alignment permutation and
checks that each candidate pair maps exactly on all 60 sites.

For lists 304980, 328935, 262063 and 44438, the run examined 275,632
entries, giving 275,515 distinct endpoints. Of 13,136 pairs in common
blocks, all had zero relative edge displacement. The mixed-edge rule
added **zero** complete blocks beyond the zero-edge rule and single
entries through 12. This is a sparse, deterministic sample of four lists.
The input construction shares fixed edges within each list. The result
does not rule out useful mixed-edge pairs in a broader search.

The experiment uses only the 10/10 and 10/9 offset rules, so it gives no
credit for pairs of two 14-turn entries. It checks physical permutations
in the native model. The existing two-model certificate verification
would still be needed before adding any new coverage to the proof.
No GPU time was used.
