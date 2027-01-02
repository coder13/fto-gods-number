# Limits on greedy edge descent

Measure projected edge distance to the nearest of the twelve goals
after each turn. Each turn changes this distance by at most one.
If a solution starts at edge distance d and spends k steps holding or
increasing it, its length is at most d+2k. This counts all steps all the
way to the full goal, including those after a first edge checkpoint.

For every edge threshold e, take the raw mass of projected edges within
e and multiply by the number of legal corner and centre assignments.
At most twelve times the cumulative trace count through e+2(k−1)
framed states can have a solution with fewer than k nondecreasing steps.
Every other state in the stratum requires at least k. Divide the deficit
by 576, rounding up, for a lower bound on full symmetry classes.
This argument uses the native legal product and orbit census, the
all-frame histogram and the completeness of trace normalization.

For k=6 and e=9 the short solution ceiling is length 19. At least
616,697,178,552,588,597,872 classes, over 94.24%, require six
nondecreasing steps. For k=7 and e=7 at least
110,085,023,676,684,597,872 classes require seven. The classes can
overlap. This excludes a global strategy with a fixed cap of five or
six such steps. The argument does not establish a distance-24 state.
The Lean file EdgeProgress.lean proves the route inequality and
conditional arithmetic. The Python script recomputes the optimized
stratum cuts from the frozen projection histogram and move grammar.
