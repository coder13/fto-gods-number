# Reverse-order anchor capacity

This bounds routes of the form B · middle · A from a goal-near anchor to
each named side-0 center slice. The anchor census includes every distinct
full state within four turns of any goal frame, charged its shortest
discovered distance. The middle uses the model's normalized words through
six turns. The endpoint factors and their costs come from `End(A)` and
`End(B)`.

The B core and A trit fix the selected twelve centers. For each B trit and
anchor palette, apply the trit and the middle. The final A core can reach
the target palette only within its orbit. The projected A core has order
11,520, so the number of compatible cores is the stabilizer size. For each
compatible core, maximize the endpoint price histogram over possible core
identities. This can overcount. Distinct routes can also reach the same
full state, so the result is an upper bound on distinct states covered.

The C++ dynamic program counts normalized middle words by their endpoint
palette orbit. The Python driver independently enumerates the first two
middle turns from all goal frames and checks their weighted counts for all
24 targets and both budgets. It also checks the projected core order and
the factors that fix the selected centers. The calculation relies on the
native checkerboard factorization. There is no Lean proof of this bound.

At radius four and middle length at most six, the upper bounds range from
10.5939% to 16.4563% of a slice at budget 21, and from 77.9534% to
116.5202% at budget 23. At budget 23, 22 of 24 slices have an upper bound
below 100%. The remaining two are inconclusive. These are bounds for the
specified route class, with collisions counted repeatedly. They establish
neither actual coverage nor an obstruction to other solution methods.

Reproduce from `lower/h200` with a C++17 compiler available.

```sh
python3 -B center-fibers-audit/reverse_anchor_capacity.py --middle 6 > /tmp/reverse-anchor.json
```

Compare with `reverse-anchor-capacity.json` after ignoring elapsed seconds.

## Seven and eight middle turns

The same dynamic program also prices seven- and eight-turn middles. At
radius four, the seven-turn cumulative bounds span 100.8356–130.8968% of
a slice at budget 21 and 384.1454–513.5418% at budget 23. Thus this bound
stops excluding a complete slice at seven turns. At eight turns the bounds
are still looser. A bound above 100% gives no evidence of actual coverage.

Run with `--middle 8` and compare against
`reverse-anchor-capacity-middle8.json`. The first seven entries for each
slice, radius and budget match the six-turn output exactly.

## Both orders together

The union of the forward and reverse route classes is at most the sum of
their respective bounds. This does not require the classes to be disjoint.
With anchors through three turns and middles through six, the maximum
combined bound is 37.6562% of a named slice at budget 23. With anchors
through four turns and the same middles, the maximum is 29.4321% at budget
21. Both exclude complete coverage for all 24 named slices under those
restrictions. At radius four and budget 23, the combined bound exceeds
100% and is inconclusive.

Run `python3 -B center-fibers-audit/combined_anchor_capacity.py` from
`lower/h200` and compare with `combined-anchor-capacity.json`.
This combines the existing computational bounds and inherits their
factorization assumptions.
