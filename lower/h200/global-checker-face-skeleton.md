# Target-conditioned face-sequence gate

For the pinned B04/04 body, take the 21 face slots of its verified
solution, in solving order. Each slot permits either signed turn on that
face or no turn. This is a target-derived family with at most 21 paid
turns. The target's 24 corner readings may vary over the 11,520 legal
corner configurations while its edge and center readings remain fixed.

The meet splits the slots 11/10. It stores **all** left words under their
exact 36-site body endpoints and enumerates the reversed right slots
from every goal frame. Reversing a right word is a bijection on its
allowed slot assignments. Equality of the body endpoints is necessary
and sufficient for a body match. For a joined word with pullback
permutation p, the only possible starting corner row c for goal g obeys
c[p[i]] = g[i] for i < 24. The code checks membership in the corner orbit
and replays the whole word. Thus the union is exact for this grammar;
different assignments can give the same word or state and are deduped
by the starting corner row. The result records the cheapest witnessed
length in this grammar, not an unrestricted distance.

The 10,460,353,203 slot assignments reduce to 177,147 left and 59,049
right assignments per goal. There were 122,067 distinct left body keys
and one raw body join across the 12 goals. It supplies the original
21-turn witness at goal 2. Literal and geometric replay passed.
The exact union contains 1 of 11,520 corners, leaving 11,519 outside
this grammar. Its increment over the pinned known witness is zero.
No result here excludes a different face sequence, a longer word, or
a different solution of any of the other corners.

The shallow control compares the complete corner/price map to a
separate Cartesian-product enumeration. Runtime was 1.713 s including
control, setup, join and replay on this machine. No GPU was used.
The body and move encoding and the 11,520-corner census remain native
premises. The general balanced-meet theorem in BodyCornerMeet.lean
does not kernel-check this Python enumeration.

Run from the repository root

    python3 -B lower/h200/global_checker_face_skeleton.py

See results/global-checker-face-skeleton.json and the accompanying
witness TSV. The test fails the full-fiber gate. Stop expanding this
face-sequence family without a proof that a target-dependent selector
can cover a substantially larger, disjoint region at the charged cost.
