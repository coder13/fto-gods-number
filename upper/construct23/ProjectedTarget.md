# Target-owned priced B segments

`ProjectedTarget.lean` reverses the selector and the common five-turn access
word to obtain a full physical `decode t`. For legal states, `recognizes`
proves that a target is in the priced family exactly when `radius s (decode t) d`
holds. `union_recognizes` handles a collection of anchors with separate prices.
It counts membership once even when several anchors recognize the same target.

`priced_target` charges the actual anchor bound `n`, B radius `d`, and five
access moves. It requires `5 + d + n ≤ k` and agreement at the selected sites.
`control` checks a real one-B-move example from source 1 at cost ≤11. It lies
inside the earlier 15-orbit certificate, so contributes no new states.

`slice_of_supply` states the missing full-slice gate explicitly. Every legal
slice-12 target must have a matching anchor and a B path whose total price is
at most 21. The recognition theorem does not prove this supply premise. Nor
does it compute the size of the overlap with an external variable-head pack.
For that comparison, decode each actual target and test the appropriate
charged radius against both families in the same physical frame. A projection
match alone is insufficient.

Build `ProjectedPalette.lean` followed by `ProjectedTarget.lean` serially,
with `SymmetryInverse` and the other imported modules available on `LEAN_PATH`.
The file prints axioms for the recognition, cost, supply and control theorems.

## Capacity veto

`ProjectedTargetCapacity.no_full_slice` rules out the specific route shape
with any ≤5-turn anchor from frame 3, one ≤11-turn B segment, and the fixed
five-turn access word and selector. It permits every anchor and every B
action, including ones failing the selected-site guard. There are 1,118,481
unrestricted anchor words and 933,120 B keys, giving at most
1,043,676,990,720 endpoints before deduplication. `AllSlicesCapacity.inventory`
supplies 1,019,744,590,233,600,000 distinct legal slice-12 states. The proof
uses symbolic list lengths without evaluating either inventory. Longer
anchors, other access words, and additional alternating segments remain open.

`no_full_slice10` extends the veto to every ≤10-turn anchor. Physical
normalization and `ProjectedCapacity.words_bound` give the generous upper
332,196,066,032,037,120 endpoints, even before enforcing the total price or
selected-site guard. This is below the named-slice inventory. The theorem
still fixes the frame, access word and selector and permits only one B run.

Build `TraceCapacity.lean`, `AllSlicesCapacity.lean`, `ProjectedCapacity.lean`, and
`ProjectedTargetCapacity.lean` serially after `ProjectedTarget.lean`.

## Alternating target-owned searches

`ProjectedMultiTarget.lean` uses the existing `MultiRunMeet` physical joins.
`target_iff` reverses a schedule from the decoded target to an anchor, and
`priced_multi` charges all runs plus the five access turns and the anchor's
certificate. `slice_gate` leaves supply for every legal slice-12 target as an
explicit premise. It permits target-specific schedules and prices.

`palette_membership` gives an exact test for overlap with the 15-orbit union:
the decoded target must be B-reachable from one of its sources. The checked
three-run control has cost ≤10 and `control_already_covered` proves it adds
zero states to that union. No new global or slice coverage is asserted.
Build after `ProjectedTarget.lean` and `MultiRunMeet.lean`.
