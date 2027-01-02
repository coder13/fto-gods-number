# Shared six-run opposite-palette atlas

This is a bounded native experiment on one edge and one named side palette.
It does not certify an entire named slice or establish the diameter.

## Construction

Fix frame 0, order ABABAB, and a trit tuple (i,j,k,l,m,n). A run is
represented by a core and a trit. Its price is the exact single-side BFS
distance for the pair. The two center equations separate because each
side's cores fix the opposite center sites and the edges. In physical
move order the first equation uses A cores and the intervening B trits,
and the second uses B cores and the intervening A trits. The edge
product depends only on the six trits. The corner action depends on
the ordered six cores.

The native join caches the first equation's hits for the fixed palette.
For each opposite palette it recovers all affordable second-side triples
using palette orbit transporters, including every stabilizer element.
In a pair of total price at most 23, one triple costs at most 11. The
other is searched only through the budget left by a cheap hit. Each
triple search chooses the first maximum-priced run and recovers that
core from the palette transporter. Its price is checked after recovery.
Each affordable pair contributes its ordered corner action, and the
minimum price per visible corner is retained. Identity runs are allowed,
so this includes shorter alternating sequences. No extra seam move is free.

The shortlist consists of the lowest edge-only price tuples for this
edge, with lexicographic ties. There are 47,481 edge-compatible tuples
at price at most 23 before center or corner constraints. The two tests
use only 2 or 8 of them. They are exact for those tuples, conditional on
the native factor decomposition and tables.

## Results

| Sample | Tuples | At most 21 | At most 23 |
|---|---:|---:|---:|
| 256 seeded opposite palettes, 2,949,120 states | 2 | 45,381 | 466,251 |
| First 32 of the same sample, 368,640 states | 2 | 6,719 | 60,540 |
| Same 32 palettes | 8 | 12,791 | 118,552 |

On the 32-palette comparison, adding six tuples contributes 6,072
states at 21 and 58,012 at 23. No states are lost. At 23, 5,352 existing
states get a cheaper witness. The eight-tuple result leaves 250,088
states open at 23, with 390–8,222 covered per palette and zero complete
palettes. Four separately selected nonfree controls give 18,027 at 23.
These controls are excluded from the sample denominator.

The two-tuple 256-palette test overlaps six states in the older priced
two-run mixed atlas. The eight-tuple 32-palette test overlaps two at
each budget. This is a comparison only with that mixed atlas, and does
not establish novelty against the full project inventory.

Every retained state was checked by composing labelled 60-site actions
and summing BFS prices. A subset was replayed in the native and geometric
sticker models. The eight-tuple test checked 136,579 retained rows,
including controls, and dual-replayed 45. The direct-core reference
agreed on every retained corner and price for the first sampled and
first nonfree query. It shares the subgroup tables and is not a Lean
proof. All witnesses can be reconstructed from the ledger's core IDs
and the tuple table in the JSON.

The eight-tuple run took 5.541 s setup, 0.881 s compilation, 2.022 s
native execution, 1.347 s row verification, 29.212 s reference checking,
and 0.102 s prior-atlas comparison. Total was 39.119 s. Native search
reported 0.047 s fixed-side scans and 0.274 s opposite-side scans.
The remaining native time includes combining products and writing rows.
The reference is an audit cost, not a required per-query production cost.

The two-tuple run selected 7,565 left triples for the 256-palette
ledger; 4,449 appear in more than one sampled palette. This demonstrates
reuse of the fixed-side work. It does not establish that the same
right-side search or full witnesses transfer. The shortlist covers no
complete sampled palette, so this construction has no demonstrated path
to a whole slice. Do not scale it by expanding every tuple and palette
without a new compression or transfer argument.

## Reproduction

From this directory, with assertions enabled and a C++17 compiler

```sh
python3 global_checker_shared_six.py --queries 256 --tuples 2 --reference
python3 global_checker_shared_six.py --queries 32 --tuples 8 --reference \
  --out results/global-checker-shared-six-8x32.json \
  --ledger results/global-checker-shared-six-8x32.tsv.gz
python3 global_checker_shared_six_compare.py
python3 global_checker_shared_six_capacity.py
```

The original 256-palette reference checked the first sampled query.
The current reference also checks the first nonfree query. The ledger
columns are query ID, corner core ID, price, tuple ID, then the six
alternating core IDs. IDs are zero-based in the deterministic
`End` enumeration. The JSON records the query palettes, tuples and
uncompressed ledger SHA-256. The corner ID is the A core with the same
visible corner state. The ledger is a positive certificate catalogue
for the selected grammar, not a certificate of unrestricted exclusion.
