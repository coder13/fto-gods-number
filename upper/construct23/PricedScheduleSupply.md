# Priced short-run supply

`ShortRunGenerator.generate_iff` identifies the exact endpoints of a finite
board schedule at total cost ≤ k on legal states. `MultiRunMeet.meet_iff`
allows independent searches from both endpoints with a common full physical
state and a combined price. Neither theorem asserts universal coverage.

`PricedScheduleSupply` selects the first generated prefix for each distinct
eight-triple score outside a supplied deny list. The score is conserved by
the final A action. `code_parts` proves the packing is faithful on legal
states. `image_injective`, `image_cost`, and `image_avoids` prove distinctness,
individual tail pricing, and separation from any denied-score A-tail family.
`archive_bound` and `avoids_archive_code` specialize to A/B/A/B prefixes,
the two three-run baselines, and the named 647 archived head scores.
The archive separation theorem requires the other head's score to be in
`archiveDeny`; establishing that membership for an arbitrary external archive
is a separate obligation.

The independent fixed-frame pilot is reproducible with
`python3 upper/construct23/short_run_pilot.py` from the repository root.
Its output is saved in `short_run_pilot.json`. At four turns the physical
three-run baseline has 34,209 endpoints and the four-run union has 37,665.
The A/B/A/B schedule has 2,859 distinct scores. Excluding all 10,563
three-run baseline scores leaves 1,214, none in the 647 named archive scores.
With the full 933,120-action A tail this gives 1,132,807,680 distinct
fixed-frame states at cost ≤15, conditional on the native score census.
This is not a count of new symmetry classes or global novelty. No complete
named slice follows. Other families can overlap.

`WholeScheduleCriterion.whole_slice` states the sufficient whole-slice
condition. For every legal centre fibre and edge, one selected head and one
trit must align every corner's A-tail endpoint with that body.
`no_four_turn_supply` rules out even the weaker common-head/common-trit
condition at four turns. There are only 69,905 raw move words through four
turns, whereas `AlternatingKernel.head_supply_lower_bound` requires at least
1,092,833,280,000 heads in this architecture. The argument permits arbitrary
four-turn heads, so it covers every short-run schedule above.
`variable_key_supply_bound` strengthens this to independently chosen
head and full A-key for each body. At least 94,864,000 heads are needed,
even granting all 933,120 A-keys for each head. Consequently
`no_four_turn_variable_supply` also rules out four-turn prefixes with
per-body or per-corner A-key choices for whole-slice coverage in the fixed
frame. It does not rule out additional charged segments or symmetry
transport. Those need priced alignment and separation as in
`AlternatingKernel.whole_slice_mixed`.

The native census is not kernel-verified. The Lean theorems establish the
parametric physical injection, cost and conditional separation, including
the legal-state score packing. The script and source data must be kept
together for reproduction. Compile `MultiRunMeet`, `ShortRunGenerator`,
`ShortRunPilot`, `PricedScheduleSupply`, and `WholeScheduleCriterion` in that
order with the project's
existing `.olean` dependencies on `LEAN_PATH` and `lean -j1`.
