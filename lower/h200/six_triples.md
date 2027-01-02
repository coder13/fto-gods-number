# Weighted products of rotation-preserving blocks

Run `python3 -B lower/h200/six_triples.py` from the repository root
with a C++17 compiler. This uses the pilot, `six_pairs.tsv.gz`,
`six_alternate.tsv.gz` and `six_fixed.tsv.gz` as baseline witnesses.
The generator checks an existing `six_triples.tsv.gz` against the
regenerated uncompressed rows and creates it only when absent.

Start with the 5,011 permutations from `six_alternate.cpp`. In increasing
turn cost, retain a block only when cheaper blocks cannot already produce
its permutation within that cost. This leaves 848 blocks including the
four single turns on the fixed axis. Include both-face turns explicitly
so a run on the axis can use one block. Opposite faces commute and each
turn has order three.

Try products of any number of blocks costing at most 23 turns. At
non-axis boundaries through depth 18, prune repeated colored states
already reached at equal or lower cost with the same continuation options.
Match against 35,472 symmetry images fixed by the rotation. Hash tables
check equality on all 60 sites. Undo the symmetry and invert each hit
before checking the native and physical models.

The run visited 75,876,342 nodes and solved 299 representatives. Of these,
43 were new against the baseline, with 3 words of length 21, 4 of length
22 and 36 of length 23. None of these 43 overlapped the 12 cases in
`six_two.tsv.gz`. Deduplicate by case ID when adding other archives.
This restricted search only supplies upper bounds for the hits.
The original gzip SHA256 is
`fb194af941a8e9292722296cba3673e8bb2e001ffa7b06b487569de480247ecc`.
