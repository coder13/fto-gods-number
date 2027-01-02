# Cross-side single-colour projections

For each of the 16 choices of one colour on each checkerboard side, project
a physical state to its complete corner permutation and the two 3-of-12
colour location masks. Take the exact distance to the projected goal set
and then the maximum over choices. Every full solution projects to a path
of the same length, so this maximum is a lower bound. The projections
cannot in general be added. Two symmetry orbits of colour pairs have
sizes 12 and 4. The native BFS quotients by goal-preserving move
conjugations fixing the chosen colours. It checks all quotient arcs and
descent, and the weighted mass is 557,568,000 per representative. Python
also checks unquotiented depth-three BFS and physical move transport.

The search comparison adds this bound after the ordinary descent mask
and static ratio. It uses the frozen 128 fixed-prefix cases at budget
12, with the same search order and a 1M-node cap. All 128 exhausted in
both modes, with no caps or solutions. Six alternating runs gave
14,283,212 vs 11,787,286 nodes and medians 6.288 vs 5.636 seconds.
The cross test cut 262,078 of 1,181,648 checks. Times exclude table
construction, compilation and loading. Table construction took about
23 seconds in this run, so this sample does not recover setup cost.
There is no measured GPU speedup or new full-state coverage. The new
native tables are computationally checked, with no concrete Lean linkage.

From the repository root, generate fresh paths. The joint bundle is
described in repeated_edge/JOINT-PALETTE-REAL.md.

    python3 -B lower/h200/global_checker_cross_palette.py --holdout lower/h200/repeated_edge/joint-palette-ratio-holdout.hex --joint-bundle /tmp/joint-new --export /tmp/cross-new --output /tmp/cross-new.json

    python3 -B lower/h200/repeated_edge/joint_palette_ratio_build.py /tmp/joint-new /tmp/ratio-new
    python3 -B lower/h200/repeated_edge/joint_palette_descent.py /tmp/joint-new /tmp/descent-new /tmp/descent-new.json
    python3 -B lower/h200/global_checker_cross_prepare.py /tmp/joint-new /tmp/ratio-new /tmp/baseline-new
    python3 -B lower/h200/global_checker_cross_search.py /tmp/baseline-new /tmp/cross-new /tmp/descent-new /tmp/descent-new.json /tmp/search-new.json

The search script checks frozen ratio, descent and input hashes and runs
24 planted positive controls in both search modes. The search result
stored here predates those extra controls; the measured search runs use
the same code and input data.

The additional run with 24 planted controls passed in both modes and
replayed all returned tails. It reproduced the exact node and cut counts,
but timing varied substantially: medians 9.892 s baseline and 12.455 s
cross. Thus the wall-time benefit is not established. The earlier
6.288/5.636 s run and this run are both retained. No production adoption
is recommended on these timings alone.
