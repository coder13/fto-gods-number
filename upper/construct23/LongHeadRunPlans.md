# Long-head / short-tail run plans

LongHeadRunPlans.lean links the joint route language to full physical
endpoints. A block stores its board, charge, and full labelled corner
permutation / trit key. A nonempty witness of at most the charge is
required. Each join is exact on legal states. The executable keyTest
and checkedBlock provide a sufficient shell-bit check for budgets
below 12, with an explicit identity-key exception for nonempty runs.

Every nonempty run can be compacted to at most eleven turns with the
same full labelled action and without increasing its cost. The
block decoder retains the original allocation and chooses a witness
of length at most eleven. keyTest_eleven certifies that all shell
keys are available at that radius. The smaller-radius bit tests are
sufficient tests, with no completeness claim.

longShort k requires at least eight alternating nonempty board runs,
at least 17 charged turns before the last run, at most four charged
turns in that run, and total charge at most k. At k=21 the head charge ranges from 17 to 20 and the nonempty
last run costs at most four, subject to the total budget. At k=23
the head may cost up to 22.

native_covers proves that every native route in this language has a
plan with the same profile and identical full physical endpoint.
certified proves legality and the budgeted solution bound for every
such plan. Decoding may shorten blocks, so a plan's charge is an
upper allocation, not a shortest-path claim. The decode_price and
decode_run lemmas give the corresponding actual words and costs.
side_classification checks the two native move alphabets.

This is a complete representation of the specified route language.
It does not establish that every named-slice input admits such a
route. No count of newly covered states, or disjointness from other
route languages, is claimed. A proof of supply or an exact union
with other routes remains necessary.

Build imports serially with Lean 4.37.1. Set LEAN_PATH to the imported
.olean directory and lean/.lake/build/lib/lean, then run
lean -j1 -o /tmp/LongHeadRunPlans.olean upper/construct23/LongHeadRunPlans.lean

The nonidentity_covers theorem preserves nonidentity labelled action
at every block, as required by the priced run-count language.

The tight_language equivalence is stronger when the source runs are
individually shortest in their labelled checkerboard subgroup. It
preserves the exact per-run price, the long-head/short-tail split and
the physical endpoint in both directions. tight_nontrivial shows
that a positive tight run cannot be an identity action. This matches
the run-price premise of the native capacity bound. It still leaves
the target-side existence of a plan open.
