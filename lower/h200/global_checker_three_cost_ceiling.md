# Three-projection binary cost ceiling

Assign each of the eight faces to full edges, all corners, or the pair
of named centre palettes. A turn costs one in its assigned projection
and zero in the others. The sum of independently minimized costs is
an admissible heuristic.

For all 6,561 assignments, the computational screen finds at least
one projection with zero cost from every legal projected state.
For edges, a deterministic stabilizer chain checks that the free
faces generate all even edge permutations. For corners, 0–1 BFS
checks zero reachability from the solved frames. For centres, the
screen uses zero paid faces.

The unweighted edge, corner and named-centre-pair ceilings are 11,
6 and 12. Consequently the sum is at most 23. A zero-cost path may be
longer than an unweighted shortest path. The generic Lean
`path_bound` theorem handles those paths separately, and
`sum_ceiling` proves the arithmetic implication. The concrete
subgroup orders and distance tables remain computational evidence.

This rules out a distance-24 certificate from this particular binary
face-allocation heuristic. Fractional prices, other projections and
coupled paths are outside the result.

```sh
python3 -B lower/h200/global_checker_center_labelled.py
python3 -B lower/h200/global_checker_three_cost_ceiling.py
```

The named-centre census uses 288 palette-preserving symmetries and
checks quotient size by Burnside. Its 474,387,120 quotient states
represent 136,604,160,000 raw projected states. The BFS checks
distance inequalities and descent; the driver replays a physical
12-turn witness. This run took about 939 seconds on the Mac.
The full histogram and witness are in
`results/family-wave/center-pair-labelled.json`. Allocation tables
are in `results/family-wave/three-cost-ceiling.json`.
