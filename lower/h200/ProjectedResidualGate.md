# Priced full-slice residual gate

`ProjectedResidualGate.lean` connects the existing 15-source inventory
to the global B03 reduction. On legal targets, `covered` is equivalent
to membership in the certified inventory `ProjectedPalette.all`.
It is also equivalent to a physical B radius with five turns charged
for access, five for the anchor, and the remaining radius fitting 21.
The native 15-source list has length 13,996,800, and its no-duplicate
and solution theorems are already kernel checked.

`upper_of_residual` reduces global upper 23 to two explicit obligations.
Every legal start needs a selected entrance, and every legal selected
target outside both the B03 orbit and the priced inventory needs a
21-turn certificate. The existing B03 classification supplies the
lost-entrance patch. The residual premise is not proved here.

For named slice 12, subtracting the 15-source inventory alone leaves
1,019,744,590,219,603,200 states under the legal-product census. The
count after also removing the B03 orbit requires their intersection.
No global coverage percentage follows from the inventory count.

With prerequisite oleans built, check from the repository root

    LEAN=lean
    export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
    "$LEAN" -j1 -o /private/tmp/ProjectedResidualGate.olean lower/h200/ProjectedResidualGate.lean

The theorems report only propext, Classical.choice and Quot.sound.
