# Reusable corner-rank transport

`CornerTransport` derives closure of the physical 11,520-row
corner table under any move word from the existing checked table.
`rank_eq` lifts a corner-only action check to the full physical
state whenever the word preserves the actual base readings. Its
`preserves` guard permits permutations among equal center colors.

`advance` is a choice-based rank map. `advance_spec` proves
its corner action, and `advance_eq` proves the resulting full
state equality on any base satisfying the guard. A separately
computed rank map can use `rank_eq` instead of evaluating
`advance`.

`criterion` pulls a budgeted destination catalogue back through
any family of body-preserving exits. It charges the actual exit
length and gives an equivalence between solving the remaining
legal ranks and solving every legal state on the fixed body.
`known` needs a soundness proof at the stated budget. A miss
is an open obligation and supplies no distance lower bound.

After building `FixedBodyPortfolio` and its dependencies, run

    lean -j1 -o "$OUT/CornerTransport.olean" upper/construct23/CornerTransport.lean

The reported theorems use standard axioms only. No new physical
coverage is counted without a concrete set of guarded exits and
sound destination certificates.
