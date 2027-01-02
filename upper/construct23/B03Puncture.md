# B03 punctured-slice certificate

B03Puncture.lean links the literal B03 state and its 23-turn word to
the physical move tables. It also checks the six bypass words from
B03-six.json and B03-extra.json, including their goal frames and legality.
Their symmetry images inherit the same bounds.

For a selected family T, remove an exception predicate O. An entrance
includes the at-most-two-turn physical word and the two paired symmetries.
A start is lost precisely when every entrance into T ends in O. The theorem
upper_B03 gives upper 23 conditional on two remaining obligations

- every legal selected state outside the B03 orbit has a 21-turn solution
- every legal lost start is a paired image of one of the six bypass states

The second obligation requires the actual selection rule and complete
entrance enumeration. The external B03_patch audit supplies native evidence
for the specified selected family, but its classification is not a Lean
theorem here. For several exceptions O_j use their union in lost. The
index j can depend on the entrance. Separate single-orbit audits cannot
establish the joint classification. joint_loss_counterexample checks the
distinction on a two-entrance example.

ReorderObstruction.lean checks a separate limitation of SelectedEightCore.
For the literal zero-trit loop [1,0,5,4] in B-shift notation, each of the
four suffixes gives a member of the certified family that cannot be reached
by that same suffix followed by *any* B word. The obstruction is a missing
paired corner/center reading. It does not exclude other heads. The native
reorder_obstruction.py enumerates the zero-trit B action closure, obtaining
11,520 permutations and exactly one shared physical endpoint between
the before/after families for each suffix. This comparison fixes the suffix
and zero-trit tail, and does not establish novelty against all low-head
routes. The Python audit is separate from the kernel proof.

Build the imported modules serially, then set LEAN_PATH to their olean
directory and lean/.lake/build/lib/lean. Run

    lean -j1 -o /tmp/B03Puncture.olean upper/construct23/B03Puncture.lean
    lean -j1 -o /tmp/ReorderObstruction.olean upper/construct23/ReorderObstruction.lean
    python3 -B upper/construct23/reorder_obstruction.py

The native closure audit uses lower/h200/model.py. The checked sources
refer to the review's followup/B03.tsv, B-selected-positive.tsv,
B03-six.json and B03-extra.json. The literal states and words are embedded
in the Lean file.
