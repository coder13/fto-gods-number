# Physical portfolios with charged exits

`PhysicalPortfolio` extends the costed-family approach to multiple
possible exits from a physical state. A portfolio supplies base states
with proved solution prices, bank words, an optional availability
mask, and actual exit words. Each valid exit has a destination and a
transported bank index. The `align` field requires equality of the
full physical endpoints, including all repeated colors. No unique
corner label or free stabilizer action is assumed.

For index `(x,y)` and budget `k`, `pulledMask` accepts an exit
only when the destination entry is available and the exit length,
destination base price, and destination bank length total at most
`k`. `residual_masks` identifies the exact intersection of the
missing masks over valid exits. `exit_sound` gives a physical
solution, and `solve_with_residual` requires direct certificates
only for the remaining indices. `upper_of_representation` requires
a separate representation theorem for **every** legal state before
it gives a global bound.

`fromPaths` constructs the base and its price from actual paths
starting at goal frames. The alignment hypothesis is still required.
The library does not prove that a supplied portfolio is complete,
that a residual has distance above the bound, or that any particular
named slice is covered.

`PhysicalPortfolioControl` kernel-checks a small physical example
with two complementary charged exits, including a commuting move
identity and a nontrivial bank word. Its scope is the control only.
Build the imported modules first as described in the project, then
run serially with the output directory on LEAN_PATH

    lean -j1 -o "$OUT/PhysicalPortfolio.olean" upper/construct23/PhysicalPortfolio.lean
    lean -j1 -o "$OUT/PhysicalPortfolioControl.olean" upper/construct23/PhysicalPortfolioControl.lean

Both files report standard axioms only.

A light native alignment screen of the 322 states in
`GuardExpandedCornerFamily` compared all 16 one-turn exits and
all 256 two-turn exits to the same literal catalogue. There were
zero one-turn matches and zero two-turn matches to a different
catalogue state. The 5,152 two-turn self-matches are reversible
or commuting controls. This test adds no coverage and does not
exclude transfers to other catalogues or symmetry images.

`symmetry_bank_sound` also permits an explicitly checked paired
symmetry between the exit endpoint and the destination bank entry.
It charges the exit, destination price and bank word, using legality
to reflect the solution through the symmetry.

After exporting the physical tables as in MixedSignatureForest.md,
reproduce the light literal-frame screen with

    python3 upper/construct23/audit_guard_exits.py /private/tmp/fto-signature-export

`align_from_conjugacy` permits a single labelled site-permutation
check on a bank word, exit and replacement word to establish
alignment for every base state. The control uses this stronger
word-level check. It is sufficient and may reject valid matches
that rely on repeated colors.
