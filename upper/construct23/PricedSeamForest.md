# Charged mixed seams

`PricedSeamForest.certified` accepts a finite catalogue of seams.
A seam has an arbitrary physical head, a list of independently priced
A/B segments, and a list of B endpoint keys. It charges each key's
certified short word, the head, and the sum of segment prices.
`expansion_eq` uses the physical replacement theorem for every
segment. `mem_iff` identifies the exact supplied physical endpoints.
Distinct B-invariant signatures of the raw seam endpoints and
distinct keys within each seam prove disjointness. The resulting
state count is the sum of key-list lengths.

`full_tail_panel` specializes to the full 933,120-key B inventory
for every seam. Its count is conditional on the supplied separator
and budget. It does not establish that such a panel covers a slice.

`PricedSeamControl.control` checks two physical seams, the empty
seam and an A–B seam with one turn in each segment. Their complete
B tails give 1,866,240 distinct legal framed states within 13 turns.
The first orbit is the solved B orbit. No global novelty or
whole-slice claim follows. In particular, a uniform full-B-tail
architecture remains subject to the separate capacity bounds.

After building imported modules, run serially with the output
directory on LEAN_PATH

    lean -j1 -o "$OUT/PricedSeamForest.olean" upper/construct23/PricedSeamForest.lean
    lean -j1 -o "$OUT/PricedSeamControl.olean" upper/construct23/PricedSeamControl.lean

All reported theorems use standard axioms only.
