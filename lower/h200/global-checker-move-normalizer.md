# Limit of site-relabelled certificate transfer

Consider a transformation on visible states of the form
(T(x)_i=c(x_{p(i)})), where (p) permutes the 60 sites, (c) relabels
visible colors, and conjugation by (p) permutes the 16 moves. Require
(T) to permute the twelve solved frames. Then (T) preserves word
cost: conjugate each move in a solution, and the transformed word ends
at the transformed goal.

The exhaustive native calculation finds **576** such visible
transformations, exactly the 576 already used for certificate transfer.
It therefore offers no additional amplification in this class.

## Enumeration

Each move has order three and its inverse is the other signed move on
the same face. A move-set conjugator induces a signed face permutation.
It preserves commutation and the cycle type of each pair product.
The commuting-face graph admits 384 permutations. Testing all 256
sign choices each leaves 96 signed maps after the pair-cycle test.

The move action has five site orbits of size twelve. For a fixed signed
map, an equivariant map on one orbit is determined by the image of one
site. Try every image, propagate all 16 transitions, and reject inconsistent
or noninjective maps. Taking products of the surviving orbit maps and
requiring a site permutation gives 384 site conjugators, realizing 48
signed move maps. For each conjugator and each possible image of the
solved frame, the visible color map is forced. Check injectivity and
that all twelve frames are permuted. This leaves 576 transformations.
The comparison is on site permutations and their maps on used colors,
so permutations of unused color labels contribute no new transformation.

The known paired group is a subset of the computed set, and both sets
have size 576. Each computed transformation also passed move-conjugation
checks and an independent dual-model replay of a transported seven-turn
word. The finite enumeration and physical linkage are native checks.
The proof of exhaustiveness is for site conjugators of the move set.
It does not exclude graph automorphisms that are not of this form,
including vertex-dependent move renamings.

## Reproduce

    python3 -B global_checker_move_normalizer.py

The result and sorted transformation hash are in
`results/global-checker-move-normalizer.json`. The local run took about
five seconds including the dual replays. No GPU was used.

## Extension to globally move-renaming graph automorphisms

The stronger `global_checker_root_period_symmetry.py` does not assume a
site permutation. Let a bijection of the reachable visible states
permute the goals and globally rename each move by a fixed permutation
of the 16 labels. Compose with a known paired symmetry to fix solved,
possible because the known group is transitive on the twelve goals.

A rooted automorphism must preserve the inverse pairing, commutation,
and the least positive repetition count of every word at solved.
Commutation of all move pairs is detected at solved in this model.
There are 98,304 signed candidates after the commutation test. Pair
periods reduce this to 96 and triple periods to 48. All 48 are realized
by known solved-fixing paired symmetries. The period of a site action is
computed from the least color period on each permutation cycle, taking
their least common multiple. Pair periods are separately checked by
direct repeated moves.

A globally move-renaming automorphism fixing solved is determined by its
move permutation: its value at any reachable state is forced by a word
from solved. Thus there are at most 48 rooted automorphisms and at most
12 × 48 = 576 goal-preserving ones. The known group realizes all 576
distinct (goal image, move map) pairs. This excludes further transfers
of this type, including ones not induced by site relabeling. It does not
exclude vertex-dependent move permutations or general graph automorphisms.

    python3 -B global_checker_root_period_symmetry.py

The result is in `results/global-checker-root-period-symmetry.json`.
This is a native finite audit, not a new Lean theorem.
