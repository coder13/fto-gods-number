# Fixed two-run templates

`FiniteTwoRunSupply.recognized_iff` identifies exactly the physical routes
for a fixed list of head/gap words and two B runs. Each run is represented
by its full labelled corner/trit key and its individual `shortKey` price.
`slice_bound` is conditional on recognition for every legal state in the
named slice. It does not establish that supply.

`template_lower_bound` proves a necessary condition even after dropping
all costs. A collection of fixed templates that reaches one representative
of every canonical base must have at least 102 entries. The injection is
from 369,600 × 239,500,800 distinct physical bases into template index ×
933,120 × 933,120 keys. The bound assumes a fixed solved frame and no
unpriced transports. It does not establish that 102 templates suffice.
If transports are allowed, include each transported template in the index
or prove a separate transport bound. The recognizer also does not cover
arbitrary interleavings, differing board orders, or suffix moves.

No new physical coverage is asserted. The exact unresolved obligation is
to supply affordable, aligned keys for all legal inputs, or to extend the
route class and prove the corresponding recognition theorem.

Compile `TwoPricedRuns`, `Guard221Symmetry`, and `SelectedTritPortfolio`
first, then `lean -j1 -o "$OUT/FiniteTwoRunSupply.olean" upper/construct23/FiniteTwoRunSupply.lean`
with their output directory on `LEAN_PATH`. The file prints its axioms.
