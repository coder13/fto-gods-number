# Two-turn whole-body transfer screen

For each of 118 frozen complete source bodies, apply each of the 224 ordered
pairs of turns on different faces. A source scramble solving a position
transfers by prepending the inverse of the path. Reduce only using same-face
identities and verified commuting moves. A body passes only when all 11,520
corner assignments have a scramble of at most 23 turns. Every passing path
was replayed on all assignments in the native permutation model.

The screen found 40 passing source/path pairs and no new body orbit relative
to the 118 source bodies. It tested 1,879,770 rows with early rejection and
replayed 460,800 passing rows. This is a sufficient transfer test, not an
exhaustive distance test. It adds no global coverage or Lean proof credit.
Source manifests and ledgers are checked/read by the script. The comparison
scope is the 118 source bodies, not the complete historical inventory.

Run from the repository root with
`python3 -B lower/h200/global_checker_two_turn.py`.
