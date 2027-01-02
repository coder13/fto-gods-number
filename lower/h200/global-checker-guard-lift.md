# A high-impact guard-lifting hypothesis

The relaxed guard K contains states with a monochromatic triple in either
of the two sets of 12 seed triples. These sets are transported from the
single seed by the 576 paired actions. This is a colour predicate only.
It does not establish the alignment, charged bridge, or short solution
required by a particular guarded-block construction.

Run `python3 -B global_checker_guard_lift.py` from lower/h200. It uses
15,400 unordered partitions per 12-site palette, each with 24 colour
assignments. It never expands full puzzle states or move paths. It checks
the 220-triple closures, builds the exact mask of identity and the 16
moves reaching K, and combines the two independent palette histograms by
integer OR convolution. Uniform balanced palettes are justified by the
native legal-product census. These fractions concern fixed-frame states,
or rotation classes with free rotation action, and are not automatically
fractions of full symmetry orbits.

The nearest relaxed guard has distance at most 1 on 135,784,368,576 of
136,604,160,000 palette pairs (99.39987814%). At distance at most 2 the
count is 136,604,159,424. The 576 remaining pairs correspond to
132,434,362,368,000 rotation classes under the product premise.

## Costed lifting

If every state in a subset Q of K has a solution of length at most 22,
then Q and every state one move from Q have solutions of length at most
23. The same rule with a two-move transfer needs a 21-turn solution.
No distance-to-solved assertion follows from the colour predicate alone.

The script bounds the worst-case missed states when only a fraction of K
is solved in 22. Count move-labelled incidences between K and its
complement. A missing K state can lose at most its exit degree, so allocate
the unknown missing states to the highest exit-degree buckets first.
Every missed non-K state with a K neighbour consumes all its entry
incidences. Allocate the resulting budget to the lowest positive entry
degrees first. Move inverses give equality of the two incidence totals.
This is a conservative union bound, allowing arbitrary correlations of
the solved subset with degree.

Under these premises, 50% of K solved in 22 guarantees at least
35.4812% of all rotation classes within 23; 75% guarantees 60.2001%.
The conservative thresholds for 10% and 50% are 17.0422% and 65.1228%
of K respectively. These are requirements on proven full-state coverage
inside K, not on the fraction of sampled palettes or successful guards.
The relaxed K itself is 35.92725207% of the state space.

Solving all of K in 21 would cover all but the 576 palette pairs at
distance 3. The residual would need its own charged proof. Solving all
of K in 20 is already ruled out conditionally by control A: its recorded
native 22-turn exclusion and replayed 23-turn scramble give distance 23,
while moves 03 reach K in two turns. A 20-turn solution there would
solve A in at most 22. The exclusion remains conditional on the native
single-target search, as documented in single_target.md.

The high-impact hypothesis is now a costed construction of a large
solved subset of K at 22 or 21, with exact overlap accounting. No such
subset is supplied by this calculation. Qualifying bridges impose
additional constraints and need independent checking. A successful
sample alone cannot establish the required fraction.
