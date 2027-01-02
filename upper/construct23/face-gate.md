# Corrected face gate and depth-four union

The corrected convention uses A faces 0, 1, 2, 5 and B faces
3, 4, 6, 7. In that B order the opposite pairs are (0,7), (1,6),
(2,3), (5,4), with trit axis weights 27, 9, 1, 3.
The edge and B-centre cut is in the 24-site order recorded in
`CheckerFaceConvention.sites`. The native geometry dump is checked
against every move and all 81 B trits.

For the gate in `correct.cpp`, write T(a) for the cut trit action.
A shift S on the opposite axis satisfies
T(last) T(a-last+S) A = T(a) A T(S).
The terminal identity is T(last) T(a-last) = T(a).
Induction over the six interruptions cancels all carried shifts.
Thus the tested product equals the opening followed by the original
schedule on the cut. Right cancellation of the original schedule
reduces exact permutation equality to the opening acting as identity.
The native audit checks all 157,464 local identities and 6,561 terminal
identities. Its 5,832 synthetic gate cases agree with the reduction.

`CheckerFaceConvention.shifted_opening_fails` proves the corresponding
physical coloured statement when the suffix actions agree universally.
`frame_move_changes` checks all 12 goal frames and all 16 moves, using
the distinct edge labels. No coloured exceptions occur for these starts.
The local trit algebra is native evidence. The Lean theorem states its
suffix-equality premise explicitly.

The 12 depth-four controls in `Deep4Panel` remain valid full-state
witnesses. `Deep4Union.criterion` combines them with a sound prior mask
and aligned packed receipts, leaving the exact intersection of their
complements. This gives credit only for identical physical destinations.

The earlier charged pilot is quarantined. Its first mixed head replays
to a different cut despite matching the packed corner key. The baseline
control aligns. Neither a packed key nor an unchecked normalized cut
certifies a mixed arrival.

`audit_hole_alignment.py` reconstructs the frozen draw 55/key 891279
coordinate (3739,42). `audit_hole_head.py` replays the two frozen
baseline and quarantined mixed heads. It uses the existing wave185
`pair.in` distance table. These checks do not independently recompute
the full matched-cap residual or provide a solution for that hole.

Run the face audit with
`python3 -B upper/construct23/audit_correct_faces.py`.
Run the head audit with and without `--mixed` to inspect the two controls.
