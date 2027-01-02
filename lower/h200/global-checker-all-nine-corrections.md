# All physical nine-turn corner corrections

The B04 body-alignment exclusion through 13 turns leaves at most nine
turns after a goal body is reached on a 23-turn route. The prior
boundary used a pinned corner bank. This check removes that bank
assumption for the nine-turn boundary.

For the solved visible body, enumerate all paths from each goal
through five turns and from the solved state through four. Join on
all 36 body readings. A join of words u and v gives starting state
goal·u·inverse(v) and solving word v·inverse(u). Conversely every
solution through nine has such a split after same-face reduction.
The native join retains all half words and checks full replay. The
Python verifier independently replays every distinct goal/corner
receipt in the geometric model.

The join found 17 starting corners at goal 0: identity at cost zero
and 16 at cost nine. The other 11 goal frames had no matches. The
17 are exactly the pinned bank's entries through nine. All 12
rotations preserve the goal set, conjugate every move, and preserve
the 11,520-corner domain; the script checks these facts. Transport
therefore gives the same correction statement at each goal body.

Consequently, for B04, any route that first reaches a goal body and
then makes a nontrivial corner correction costs at least 14+9.
At 23 it must pay exactly those two lengths. This applies to any
physical correction through nine, including state-dependent words.
A complete fiber using only nontrivial corrections needs at least
720 distinct goal/alignment choices, since each contributes at most
16 corners. Including identity gives the weaker floor 678.

This does not exclude direct solutions of length 14–23, or paths
whose first goal-body visit is at their final state. It does not
give a global diameter bound. The 13-turn body exclusion and the
nine-turn join are native computational evidence. The arithmetic
consequences are kernel-checked in BodyCornerBoundary13.lean.

Run from the repository root

    python3 -B lower/h200/global_checker_all_nine_corrections.py

The result and dual-replayed witnesses are under
lower/h200/results/global-checker-all-nine-corrections.*.
The run took about 1.5 seconds on this machine. No paid work was used.
