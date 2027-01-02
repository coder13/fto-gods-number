# Charged alternating checkerboard routes: selected-slice veto

Consider routes from any of the 12 solved frames of the form
`p H_A u H_B v H_A ...` or with A and B exchanged. Each H factor is a
whole labelled checkerboard action priced at its shortest internal distance.
Each seam is an arbitrary word of at most two turns. The prefix p has exactly
k arbitrary turns, for k = 0, 1, 2. The total charge is the sum of all
turn costs. The script counts tuples, not distinct full states.

## Normalization and counting

A seam between A and B can absorb an A turn on its left or a B turn on
its right. If it has two turns, every pattern except B then A can be
absorbed. Thus it is enough to allow the empty seam or one of 64 signed
B-then-A pairs, at charges zero and two. Reverse the sides for the other
orientation. Absorption cannot increase total cost. Identity factors
pad shorter alternating sequences. This argument does not allow arbitrary
longer seams.

On each side, the 369,600 named palettes have 15,400 unlabelled
partitions. The 288 side-preserving paired symmetries act on these
partitions. The program constructs their 698 orbits and checks that
the selected, symmetry-saturated palette set contains all 24 names
for each of its 288 partitions per side. The set is a union of orbits.
Every side-preserving symmetry conjugates each checkerboard to itself,
preserving its internal distance, and permutes the charged seam words.
Consequently the price histogram of transitions from a partition
to destination orbits is independent of its representative.

The dynamic program starts with all 12 frames and the requested
prefix words, then alternates H transitions and seam transitions.
It keeps the full cost histogram at each orbit. It sums mass in
selected orbits on side 0 and side 1 separately, then sums over both
starting orders. A full state in the saturated selection must hit
at least one side. The resulting sum is an upper bound, not an
exact union: different tuples and the two sides may overlap.
The native product census supplies the population of full states.
The script checks total mass by independent polynomial convolution
and compares all destination-orbit counts with direct unquotiented
transitions for up to two factors at cost at most three.

The paired group preserves the route language when both sides,
both starting orders and all frames are included. Let E be the holes
in the original 24 named slices. Each hole in the saturated union
is an image of an original hole, so its size is at most 576 |E|.
This gives the lower bound ceil((selected population - tuple upper)/576)
on original holes whenever the difference is positive.

The original slices contain 24,473,870,165,606,400,000 full states.
Their saturation contains 13,965,133,586,362,269,696,000 under the
native legal-product census. These are fixed-frame state counts,
not symmetry-class counts.

## Consequences

With no prefix, budget 21 and five alternating factors, at most
8,799,957,803,861,191,043,136 tuples hit the saturated selection.
At least 5,165,175,782,501,078,652,864 saturated states are
uncovered by this language. Hence at least 8,967,319,066,842,150,439
original states are uncovered (36.6404% of the original population).
Six factors are not vetoed by this count.

At budget 23, four factors have at most
8,220,763,437,240,590,409,024 tuples hitting the saturated selection.
This leaves at least 9,972,864,842,225,137,651 original states
uncovered (40.7490%). Five factors are not vetoed. A single arbitrary
prefix turn can invalidate a veto; consult the exact-prefix rows in
the JSON. Inconclusive counts do not establish coverage.

For up to two arbitrary prefix turns and four factors at budget 21,
the saturated-selection tuple bound is 27.586314% of its population.
The original 24 slices therefore have at least
17,556,715,233,620,291,862 uncovered states (71.736571%).
At budget 21, five factors with even one prefix turn are inconclusive.
At budget 23, four factors with one prefix turn are already
inconclusive. The JSON distinguishes exactly k from at most k;
the latter sums tuple upper bounds across prefix lengths.

This is a restriction on a route language, not a lower bound on the
unrestricted distance of any state. No new solved states are credited.
The arithmetic and orbit computation are native, not Lean certified.

Reproduce from this directory:

    python3 -B global_checker_interleaved_projection.py
