# Reusable priced multi-arrival cover

`MultiArrivalCover.lean` separates a projected cover from physical alignment.
A root is a bounded full state. Each arrival supplies a solved frame, a
physical head, a B-only bridge from the root to the head endpoint, and a
residual radius. The producer checks the bridge on all sites and charges
head length plus radius at most 23.

For each root coordinate `(c,e)`, `Fits` identifies an arrival and a
residual coordinate `(c',e')` with a certified radius bit. The bridge
composes with that coordinate to the original root coordinate, checking
both corner and edge actions. `covered_native` uses the existing shell
witness and physical action theorem to construct a charged solution for
every B suffix of the root. The bridge identifies the coordinate change
and is not charged as a free move in the solution.

`covers_rehead` lets a fixed projected cover be reused for another
collection of physical heads when the bridges and radii are unchanged.
The new full-state alignment and actual head costs remain obligations.
`identity11_covers` is a kernel-checked positive control for the
one-arrival radius-eleven case.

This theorem does not certify the 1,053 native blocks automatically. The
native verifier's normalized permutations must be exported as B words
(or otherwise linked to B actions), and its finite radius cover must be
linked to `Covers`. Stabilizer multiplicity and disjointness across
different root blocks are separate obligations. Reusing a key alone
cannot establish physical alignment.

After building the dependencies listed in the adjacent README, compile
with `lake env lean -j1 -R ../upper/construct23 -o /tmp/MultiArrivalCover.olean ../upper/construct23/MultiArrivalCover.lean`,
with the directory containing the compiled `MultiheadBlocks` on
`LEAN_PATH`.
