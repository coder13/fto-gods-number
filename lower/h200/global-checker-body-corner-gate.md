# Target-conditioned body-to-corner gate

Fix the physical edge and both center colorings of B04 row 04. The
input is frozen in `global-checker-body-corner-target.tsv`, copied from
the first row of the review's B-selected-positive.tsv (SHA-256
`bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c`).
Its supplied 21-turn solution passes both physical checkers. The body
is fixed and the 11,520 legal corner choices are the target fiber under
the native product premise.

The proposed rule chooses a body alignment from the target to any of
the twelve goals, then appends a rotated word from the pinned
corner-only bank. Charge the actual alignment length and bank price.
For each alignment with labelled corner pull p and goal f, pull each
eligible bank starting corner back by p. OR these corners across
alignments, keeping a cheapest witness. This gives the exact union for
the bounded alignment grammar and pinned bank, with residual the
complement in the 11,520 corner configurations. The corner choice does
not affect the body join because the site sets are invariant.

## Result and stop gate

All alignments of length at most ten were searched by a target/goal
5+5 meet. Both the hash-based witness join and an independently sorted
inventory count found zero matches for every goal. The exact union
for this bounded rule is **0/11,520**, with **11,520** remaining.
The planted ten-turn case was recovered, and a separate literal
0–4-turn search agrees with the 2+2 join on a planted state.

There is a further necessary capacity gate for this bank. No alignment
can cost less than 11 for this body, so at budget 21 each alignment
can supply at most 17 corners, requiring at least 678 distinct
alignment/goal choices to cover the fiber. At budget 23 the corresponding
limits are 461 corners and at least 25 choices. These follow from the
bank's cost histogram through 10 and 12 respectively. They are upper
bounds per alignment and ignore overlaps. Neither threshold has been
shown attainable.

Stop this ≤10 alignment search on this body. A broader test would need
to establish enough distinct charged alignments at lengths 11 and above
and compute their translated corner masks. The known direct 21-turn
receipt already demonstrates that a failed restricted gate is compatible
with a short unrestricted solution. No full named slice or global
coverage is claimed.

## Completeness and cost

`BodyCornerMeet.meet_complete` proves that a path of length at most
2d on an invariant projection has a meeting of normalized halves of
length at most d. The native join uses the 36 edge/center sites and
the same adjacent-face grammar as `Fto.Lower.Normal`. It keeps all
half words at the meeting, so no corner action is lost. The independent
counter checks the grammar and uses a sorted array. The native
implementation, frame correspondence and legal-product premise remain
computational inputs to the numerical result.

The recorded run took about 9 seconds including compilation, bank
validation, both joins and controls. The hash join used 485,354 distinct
left keys and 5,843,340 right nodes across the twelve frames. The
corner bank and target are pinned by hashes in the result JSON.

From the repository root run

    python3 -B lower/h200/global_checker_body_corner_gate.py

For the generic Lean proof, with the repository's Lean toolchain built

    export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
    LEAN=../lean-4.37.1-darwin_aarch64/bin/lean
    "$LEAN" -o /private/tmp/fto-check23/ChargedSourceAbsorption.olean lower/h200/ChargedSourceAbsorption.lean
    "$LEAN" lower/h200/BodyCornerMeet.lean

The generic theorem reports only the standard Lean axioms.
