# Exact incidence cuts for partial checkerboard catalogues

Fix one physical edge and one pair of centre orbits. Each of the two
checkerboard slice systems partitions the same (GM) positions into (M)
slices of (G=11520) positions. Let (d_{ij}) be the exact intersection
size of A slice (i) and B slice (j). Each row and column sums to (G).
Let (a_i,b_j) upper-bound the positions the respective catalogues can
cover in those slices, and let (e) upper-bound all other coverage.

For any excluded A and B sets (X,Y), the number of holes is at least

[
max(0,GM-G|X|-G|Y|+sum_{iin X,jin Y}d_{ij}
            -sum_{i
otin X}a_i-sum_{j
otin Y}b_j-e).
]

The intersection term follows by inclusion-exclusion. Overlapping cuts
cannot be added. A positive bound rejects completeness of the specified
catalogue. It says nothing about other possible solutions.

The best such rectangular cut is a maximum-weight closure problem.
Starting with no excluded slices, excluding (i) costs (G-a_i),
excluding (j) costs (G-b_j), and excluding both earns (d_{ij}).
Create one reward node per nonzero intersection, with arcs requiring
both slice nodes. A minimum cut gives the maximum reward less cost.
A zero-capacity slice need not be excluded because its cost is (G)
and its total possible reward is at most (G). This permits a sparse
representation when only a few slices have nonzero capacity.

The optimizer is untrusted for the bound. `verify_cut` evaluates the
displayed certificate directly. `ExactIncidenceCut.lean` proves the
integer inclusion-exclusion and coverage inequalities, conditional on
the stated counts and capacity assumptions. The physical incidence
construction and max-flow implementation remain computational checks.

The frozen pilot reconstructs packed slices on the 48 repeated edges
and counts their intersections by actual 60-site actions. It finds 11
mixed sectors and six overlapping positions in total. The strongest
improvement over the spectral cut in this packed-only sample is one
position. The result offers no material global coverage improvement.
There are also 1,000 exhaustive small regular-incidence controls and
88 synthetic partial-capacity controls on the physical tables.

Reproduce with Python 3 and a C++17 compiler

```sh
python3 -B lower/h200/global_checker_exact_cut_reproduce.py
```

The output is in `lower/h200/results/family-wave/exact-cut-pilot.json`.
The archive member hashes are checked before rebuilding the input.
The pilot omits all other catalogues. Full physical incidence tables
for dense arbitrary partial catalogues can be expensive, and a
catalogue capacity must be a genuine upper bound to reject a schedule.
