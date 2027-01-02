# Two-turn middle runs

For each middle b at checkerboard distance two, the native full-site
enumeration finds an involution k in H_A with l = b⁻¹ k b in H_A.
The action (a,c) → (ak,lc) preserves abc. It partitions outer-factor
pairs into pairs, including pairs with an identity factor. Give an
identity factor infinite cost to restrict to nonempty runs.

On each right coset {a,ak} and left coset {c,lc}, there are two such
orbits. Their costs are the minimum of the two sums of factor distances,
plus the two turns of b. Counting these orbits bounds the number of
distinct products at each cumulative budget. Distinct orbits may still
give the same product, so the count is an upper bound. Grouping cosets by
their ordered distance pairs makes the calculation small.

The implementation checks the involutions on all 48 middle elements
and independently brute-forces the fixed-middle product counts through
six turns. It replaces only the two-turn-middle contribution to the
raw triple bound. Disjoint triples of runs can then be multiplied,
ignoring any additional overlap. The six-run upper bound is
75,518,554,055,553,587,321,395, or 2.40443 times the
rotation-normalized population. This does not rule out six runs,
prove coverage, or establish a new diameter bound. One-turn middle
corrections are not included in this calculation.

Run `python3 -B lower/h200/global_checker_two_middle.py` from the
repository root with a C++17 compiler. Enumeration and identification
with the physical model are computational checks. The generic
collision criterion is in `CheckerTripleFibres.lean`.
