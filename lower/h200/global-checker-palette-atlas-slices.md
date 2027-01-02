# Fixed-edge palette atlas

This experiment tests a bounded target-first A/seam/B family on all 24 named
slices at literal edge `201b18231c1d1e1f1a212219`. It does not cover an
entire named slice or establish global novelty.

## Construction and accounting

Enumerate visible prefixes through four turns. For each seam and B trit,
match the edge and the required active palette. Retain every valid active
transporter, including stabilizer ties. Write the resulting prefix action's
corner permutation as P and normalize its opposite palette by the inverse of
P's action there. A recipe consists of the slice, normalized palette q, P,
B trit n, and the cheapest recorded prefix word. For every B core d, the
resulting corner action is P d and its charged price is the prefix length
plus the exact B-core/trit price for (d,n).

For a fixed slice and edge, the pair (q, P d) identifies the visible state:
the active palette and edge are fixed, the corner action identifies the
corner state, and applying that action to q recovers the opposite palette.
The 11,520 core corner actions are distinct. Consequently masks indexed by
(q, final corner action) give an exact physical union for this construction,
including nonfree active palettes. Separate masks price the union at 21 and
23. The native union is independently checked with Python integer bitsets
on every retained bucket. The 262 recipe representatives are physically
replayed in both models. These are native checks, with no new Lean theorem.

## Results and limits

At depth three, all 345 candidate recipes were dominated by an existing
equal-or-cheaper diagonal recipe on slice 12. At depth four, slice 12 gains
322,188 states at 21 and 279,901 at 23 over its recorded twelve-frame
diagonal atlas. Some improvements at 21 concern states already covered at 23.

Across all 24 named slices at the fixed edge, the marginal is 2,457,707 at 21
and 2,552,098 at 23 against the explicitly selected ledgers. Slice 12 uses
the exact union with its existing diagonal atlas. For the other slices the
literal edge differs from the named prior ledger routes. This comparison
does not establish disjointness from other historical inventories or from
symmetry images outside the compared ledgers. The entire new atlas has at
most 262 × 11,520 = 3,018,240 states, so repeating this fixed family cannot
close even one full named slice of 1,019,744,590,233,600,000 states. It is
therefore a transfer control, not a scalable whole-slice certificate.

The run took 16.336 seconds in the recorded local run, including 10.234
seconds of setup and 0.278 seconds in the native union. The remaining time
includes independent bitset checking and replay. Existing input production
is outside that timing.

## Reproduction and evidence

Run from this directory with Python 3 and a C++17 compiler.

    python3 global_checker_palette_atlas_union.py --execute
    python3 global_checker_palette_atlas_depth4.py --execute
    python3 global_checker_palette_atlas_slices.py

The first two commands reproduce the slice-12 diagonal comparisons. The
last uses the frozen selected ledgers and writes the 24-slice results.
The gzip files in `results/global-checker-palette-atlas-slices-*` contain
bucket counts and priced recipes. The JSON records SHA-256 hashes of their
uncompressed contents. Recipe columns are slice, normalized palette hex,
P index, B trit, prefix cost, and hexadecimal move digits. Append
`End(B).path(81*d+n)` to the prefix for any eligible core d and trit n.
The counts file contains packed (slice, palette), number at 21, number at 23.
