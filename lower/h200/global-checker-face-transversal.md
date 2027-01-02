# Index-12 face subgroups and the 23-turn budget

The project's Pi research identified two face subsets whose labelled
site-permutation subgroups have index 12. The
[native checker](global_checker_face_transversal.py) reconstructs their
Schreier chains from the move tables, verifies each added generator's
recipe and checks every Schreier generator. It also checks that the
12 free rotations belong to the full group and represent distinct
cosets of each subgroup. The [result](results/global-checker-face-transversal.json)
records the orders and word counts. The chain construction adapts the
Pi research code.

Let G be the full labelled group, H one of these subgroups, and R the
rotation group. The index and coset check give G = H R. Thus every
position modulo rotations has a representative generated from the
fixed solved frame using faces of H, with no bound on the number of
turns. The index alone gives no short representative.

## Fixed-face obstruction

For a fixed face set J, count normal scrambles from the fixed solved
frame through 23 turns. Combining same-face turns and ordering
commuting opposite faces gives a normal representative without
increasing length. The [Lean volume calculation](../../lean/Fto/Lower/GlobalCheckerFaceVolume.lean)
checks the native commutation relation and the two counts.
Every such scramble gives at most one position modulo rotations.
The census has 31,408,133,379,194,880,000,000 positions.

| Fixed faces | Normal scrambles through 23 | Fraction of census at most |
|---|---:|---:|
| 0, 2, 3, 4, 5 (mask 61) | 67,368,214,791,636,204,307 | 0.2145% |
| 0, 1, 2, 3, 4, 6 (mask 95) | 26,806,379,578,134,428,509,453 | 85.3485% |

Neither fixed subgroup can supply a 23-turn representative of every
position from the fixed solved frame, even if every normal scramble
is distinct. This conclusion concerns the fixed face sets. Freely
choosing a conjugated face set or using other faces changes the search.
It provides no lower bound of 24 for the unrestricted puzzle.

## Allowing turns outside the subgroup

The native dynamic program also counts normal scrambles by the number
of turns outside J. At most two outside turns for mask 61 give a
64.6264% capacity ceiling. At most one outside turn for mask 95 gives
a 971.0131% ceiling, which is uninformative about actual coverage.
Thus a fixed-frame 23-turn representative scheme needs to permit at
least three outside turns for mask 61 or one for mask 95. These are
necessary volume conditions, and they do not establish that those
budgets suffice. Replacing or commuting turns cannot increase the
outside-turn count.

There is also a bound allowing the face set to vary. Counting normal
scrambles by their exact support gives at most 9,914,510,815,233,586,706,721
scrambles through depth 23 using at most five distinct faces.
This is **31.5667%** of the census, even before duplicate positions
are removed. The dynamic program checks its support counts by
independent subset inversion. Thus allowing a choice of five faces
per scramble still cannot cover all positions in 23 turns.

Reproduce with

```sh
python3 -B lower/h200/global_checker_face_transversal.py --census
(cd lean && lake build Fto.Lower.GlobalCheckerFaceVolume)
```

The optional census checks the full labelled order
158,260,810,061,489,362,698,240,000,000 and all 419,904
solved-colour stabilizers. Each move is even on each site orbit.
The corner action is free on its 11,520-colouring orbit, and edges
have distinct labels. A stabilizer must therefore fix both corners
and edges, and can only permute same-coloured centres evenly in
each centre orbit. There are 648 choices per orbit. The checker
verifies that all 648² choices belong to G. Dividing by this
stabilizer and the 12 free rotations gives the census above.

The Schreier-chain verification and the interpretation of the full
state census remain native checks. The Lean file verifies the move
commutation and numerical recurrence. A full global diameter proof
would still need a costed representative for every position.
