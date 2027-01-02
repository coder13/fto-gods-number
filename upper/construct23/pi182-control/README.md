# Pi182 split-product interface

The pinned archive is Pi182's portable native certificate, SHA-256
`4fcb8e92f9007f64424250646da6399ee22a7ad0103151013d488cfbde4b4ec7`.
The original claim concerns one checkerboard orbit, reported natively as
933,120 positions, with 18 corners on each of 51,840 bodies. It does not
cover all corners of those bodies.

## Checked here

* `SplitProduct` proves projection commutation for a stable site partition,
  reconstruction from both projections, and costed physical coverage by a
  head followed by a tail. The actual eight checkerboard moves preserve
  the corner/active-centre partition.
* `MaskedProduct` proves a shared-bit certificate. A bit names a single
  ordered route. Both projection masks must contain that bit. `SplitBank.toBank`
  reduces the two soundness obligations to projected tail computations.
  `Bank.region` gives coverage for any region with the required matches.
* `Pi182Heads` checks the 16 move permutations and 12 goal frames against
  the Lean model, imports the 692 expanded physical heads, and checks their
  length bound. It proves `head_cover` for any listed head and stable tail.
  The archive's example is checked both by direct replay and by head 688
  followed by moves 4, 3, 15. Its full word costs 23.
* `audit.json` records the bounded native check of all 692 expanded heads
  and the example. The expansions use the four supplied transformations.
  Lean uses the expanded physical words directly, so it does not need a
  symmetry-preservation assumption for those words.

All three Lean files passed local kernel checking. Their printed axioms
are limited to propext, Classical.choice and Quot.sound. No full orbit
census was rerun.

## Remaining certificate obligations

1. Specify the target region in Lean, including its fixed edge and centre
   coordinates, and prove that the intended H orbit is contained in it.
   One approach is to check the anchor and preservation of its coordinate
   sets under each of the eight H moves. The existing site-stability theorem
   handles the projection partition, but does not establish a specific
   orbit's coordinate catalogue.
2. Supply the head/tail route catalogue with actual length costs. For a
   `SplitBank`, every route ID must decode to the same head and tail on both
   sides. Heads may use different goal frames. Require the tail to use only
   H moves and the combined cost to be at most 23. Only the advertised
   routes need checking. No shortest-tail or exhaustive BFS claim is needed.
3. Certify both projection soundness tables. For each advertised bit, the
   corresponding projected tail computation must equal its advertised key.
   These checks can use the stable projected transition law rather than
   replaying the full state for every pair. Include complete corner values
   and the active centres in the first projection, and edges and inactive
   centres in the second.
4. Prove a nonzero mask intersection for every required target pair.
   Check the same route ID on both sides and the ordered cost. The native
   implementation's 81-bit right-output masks are not themselves route-ID
   masks; a sound conversion needs a witness for each advertised output or
   a verified local transition/union construction. Merely copying those
   masks into `SplitBank` is unsound.
5. If claiming the exact 933,120 count, additionally prove injectivity of
   the coordinate representation and reachability of the claimed pairs.
   Upper coverage alone only needs orbit inclusion. Global owns the
   disjointness and multi-orbit accounting.

The small control establishes the interfaces and one physical replay.
The full Pi182 orbit has not been kernel certified here. No global
novelty or diameter bound is claimed.

## Reproduce

From the repository root, run
```sh
python3 upper/construct23/audit_pi182_control.py
python3 upper/construct23/emit_pi182_heads.py
```
From the Lean directory, compile ArrivalUnion and SplitProduct as
`ArrivalUnion.olean` and `SplitProduct.olean` in a temporary directory,
put it on LEAN_PATH, and check MaskedProduct.lean and
pi182-control/Pi182Heads.lean with `lake env lean -j1`.
