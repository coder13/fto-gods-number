# Corner/edge join with center correction

The pilot enumerates all trace-normal scrambles of length at most six and
joins two halves on their corner and edge actions. Each matching pair gives
a scramble of at most twelve turns with the requested corner and edge action.
It then tests whether appending one of the verified short center-kernel
actions gives the target within 23 turns. A kernel action fixes all corner
and edge sites. The join uses the fixed solved frame and this specific
ordering of the two stages. It is a positive search, not an unrestricted
negative certificate.

The frozen 64-target panel yielded zero solutions. Eight planted controls
were recovered and replayed in both models. The run used 6,295,329 half
scrambles and 104,956 nonidentity kernel actions, and took 28.22 s end to
end on the test Mac. A separate panel of 32 random legal 23-turn scrambles
also yielded zero solutions and recovered all eight controls. Random
scrambles are not uniform legal states. Neither panel establishes unique
global coverage or a GPU rate.

The companion pure-cycle experiment verifies all 880 supplied cycle scrambles
in both models. Dijkstra computes exact minimum costs in that restricted
macro language on each independent center palette. At 23 turns the two
palettes together cover 100,175 of 136,604,160,000 color pairs, conditional
on corners and edges already being solved. These are constructive costs
within the macro language, not full-puzzle distances.

Reproduce with `python3 -B center_join_pilot.py NEW_REPORT
--real-targets REGION`, where REGION is the frozen independent-region
directory, or omit the flag for the random panel. The native join includes
the project's center-kernel enumerator. Run
`python3 -B center_cycle_cost.py NEW_COST_REPORT` for the macro costs.

## Interleaved correction

A second implementation allows the kernel scramble before, between, or
after the two projected halves. On the same 64 frozen targets it found zero
solutions. All 12 planted controls spanning the three placements were
recovered and dual-replayed. The run took 27.16 s end to end. It performed
49,240,517 kernel checks. This does not rule out solutions with a different
phase split, a different solved frame, or more general interleavings.
Run `center_join_interleaved.py NEW_REPORT --real-targets REGION` to reproduce.

## Capacity obstruction

For this architecture, each projected half has at most 6,295,329 normalized
scrambles, including 5,808,384 at depth six. The audited kernel inventory
has 5,136, 6,736 and 93,084 actions at costs 10, 11 and 12.
Allowing all three placements and counting duplicates gives at most
3,057,410,596,101,854,517 outputs from one fixed solved frame. For cost 12
the two depth-six halves cannot both be used under the 23-turn budget.
Even multiplying by 12 solved frames gives less than 0.01% of the
376,897,600,550,338,560,000,000-state fixed-frame legal-product census.
This is an upper bound on this restricted architecture. The denominator
and kernel counts depend on the project's computational census.

`center_join_capacity.py NEW_REPORT` recomputes the numbers.
`Fto/Lower/CenterJoinCapacity.lean` proves the generic list bound and
numeric inequality, conditional on linking those census inputs.

## Arbitrary placement

The broader bound allows the center action at any position in a 23-turn
scramble. Normalize the two surrounding segments independently by combining
consecutive turns of the same face. For length i, there are at most 1
segment for i=0, or 16 × 14^(i−1) for i>0. For each kernel cost d,
sum the products of segment counts over i+j ≤ 23−d. The three
kernel-placement bounds above are replaced by this sum, which includes
every split. The resulting upper bound, including the short plain inventory,
is 274,195,737,287,563,287,845 outputs per fixed frame. Even with 12 frames
it is under 1% of the legal-product census (about 0.873%).
The bound also covers paths with multiple such actions when at least one
occurs as a contiguous block. It does not cover paths with no such block,
or schemes using only longer kernel actions. The arithmetic and generic inventory bound compile in
`Fto/Lower/CenterInsertionCapacity.lean`. Recompute with
`center_insertion_capacity.py NEW_REPORT`.
