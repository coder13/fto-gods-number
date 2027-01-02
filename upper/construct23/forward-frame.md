# Forward arrivals in an aligned frame

`ForwardFrame.lean` supplies the arrival-first interface with an explicit
initial frame. `covered` reverses the B finish first and the arrival second.
`aligned` transports an arrival through a witnessed full-state B route.
`aligned_stabilizer` gives equality of the native stabilizer predicates in
every symmetry index, since the complete endpoints are equal. The frame is
part of the route premise. No projected-edge equality is substituted for it.

`Control` uses frame 2 and the actual mixed-aligned receipt `6367b6bf`.
The first arrival followed by its eight-turn B alignment and a B turn
equals the second arrival followed by that same B turn. Both routes fit
within 23 turns. The route and equality are checked by the Lean kernel.
For the original solved-frame API use `ArrivalUnion.Forward.wordArrivals`.
Conjugating a finish to the other side of the arrival would require charging
the conjugate and checking its membership, as described in `arrival-union.md`.

Run from `lean/` with the project Lean toolchain
`lake env lean -j1 ../upper/construct23/ForwardFrame.lean`.

## Bounded mixed-return fan

`mixed_return_fan.py` tests `u k a t` on the two aligned 13-turn roots.
Here `k` is one of the 48 six-turn B-core words, `a` is one A move,
and `t` has zero, one or two B moves. The baseline is the union of both
roots' complete B orbits and their one-A extensions. The script checks
the physical core generator equations and trit closure, then tests full
states for membership in that baseline. It deduplicates outside states in
their fixed frames and retains the shortest enumerated word.

There are 56,064 candidate routes, of which 9,984 lie in the baseline.
The other 46,080 routes yield 41,450 distinct fixed-frame states, with
4,630 repeated endpoints. Retained lengths are 21 for 4,608 and 22 for
36,842. All retained native words were replayed. A small deterministic
sample also passed the geometric replay. `new.tsv.gz` contains state hex,
frame index, scramble word, and source receipt key. Invert the scramble to
obtain a solving word. `summary.json` records input and uncompressed receipt
hashes. The complete receipt list is a native computation. The Lean theorem
certifies the general word reversal argument and the concrete alignment
control, not the numerical census or all individual receipt files.

Reproduce from the repository root with
`python3 -B upper/construct23/mixed_return_fan.py --output /private/tmp/fto-mixed-return`.
The baseline omits other roots, symmetry images, and historical inventories.
The count therefore gives additional fixed-frame endpoints relative to
these two roots alone. It gives no global novelty or global coverage claim.
