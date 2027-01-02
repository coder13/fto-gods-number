# Matched-edge frame and trit transfer

The fixed physical edge and named palette are those in
`global-checker-six-diagonal.md`. For each of the 12 goal frames, select
the eight lowest edge-only-price ABABAB trit tuples, with lexicographic
ties. The frame-zero atlas is the existing one. On the same 32 sampled
opposite palettes and four separately reported nonfree controls, the
native join verifies all six-run prices and full labelled actions.
Physical corners are indexed in frame zero before taking unions.

Every positive endpoint supplies a five-run prefix. As in the diagonal
rule, move the last B trit ahead of the B core, charging its price with
that core. Normalize by the visible corner action P of this prefix.
The key q and the unique last core P^-1 g give the exact priced test.
The native union includes all corners and opposite palettes for each
recorded key, including nonfree palettes. Its complement is all zero
bits and absent keys. It is exact for the recorded prefixes, not for all
six-run words.

| Fixed edge and named palette | ≤21 states | ≤23 states |
|---|---:|---:|
| Frame-zero diagonal | 15,856,667 | 118,001,676 |
| All recorded frames, diagonal | 16,817,652 | 130,045,874 |
| Distinct increment | 960,985 | 12,044,198 |

The stripe has 4,257,792,000 states, of which 4,127,746,126 remain at
23. There are 443 complete *diagonal keys*, which need not be complete
physical palettes. The separate 32-palette sample union is 13,342 and
130,154 at 21 and 23, versus 12,791 and 118,552 at frame zero. The four
nonfree controls give 3,810 and 19,799 versus 3,667 and 18,027.

All-in runtime was 18.572 s, including all frames, native compilation,
78,180,709 shifted-mask translations, 88 sampled frame replays and 24
additional diagonal replays. All 21,426 distinct new sampled endpoints
were checked in the diagonal union. The separate audit checked all
20,424 new or cheaper prefix recipes, count hashes and monotonicity;
16 new/nonfree keys were checked by explicit last-core enumeration.
The native tables and physical model are computational evidence.

## Charged transfer to other physical edges

For each of the additional recorded prefixes, consider replacing the
last trit by any of the 81 B trits. This can change the fixed palette.
Retain only named-palette matches after the unique side-preserving
paired symmetry, conjugating the B trit and core and retaining their
price. The code checks that these symmetries permute B generators.
Exclude all previously reported literal slice/edge buckets.

The bounded pilot selects the cheapest 64 prefixes plus the cheapest
prefix for each of the 41 original final trits, 96 prefixes total.
It adds 302,707 states at 21 and 874,508 at 23 on one new edge in
slice 12, `2120221a1e1b181d1c19231f`. All 96 recipes and their
last-core unions pass the separate direct audit; 16 products were
dual-replayed. The pilot took 2.212 s including setup and compilation.

There is a stronger scope check. For a given original trit n, the
edge and fixed palette immediately before that trit are determined by
the common original edge and palette. Hence the named destination
bucket after replacement by n' depends only on (n,n'), independently
of the prefix. Checking all 41 × 81 pairs yields only one new named
bucket. Summing the affordable last-core counts for all 20,424 available
prefixes, without removing any state collisions, gives at most
981,863 states at 21 and 13,440,928 at 23. This veto applies to this
specific trit-replacement transfer and recorded prefix bank. No full
slice can follow from it, so the full prefix expansion was not run.

The selected disjoint union with the six transfers in
`global-checker-six-transfer.md` is 226,060,384 states at 23 across
the named slices. Other historical inventories have not been reconciled.
No held-out slice or global diameter is certified.

## Reproduce

    python3 global_checker_six_frames.py
    python3 global_checker_six_frames_audit.py
    python3 global_checker_six_frames_audit.py --word Q G 23
    python3 global_checker_six_trit_transfer.py
    python3 global_checker_six_trit_audit.py

The frame recipe file stores Q, P, final trit, prefix price, frame,
tuple index and five core indices. The trit-transfer recipe file stores
slice, edge, Q, P, conjugated trit, prefix price, replacement trit before
conjugation, paired-action index, frame, tuple index and five cores.
The JSON files pin uncompressed hashes and all selected tuples.
