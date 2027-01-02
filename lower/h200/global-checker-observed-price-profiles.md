# Permuted price profiles from the positive controls

The five paired orbits in global-checker-price-witness-audit.md use
five distinct multisets of normalized run prices. Extend each by
allowing every permutation of its prices, either starting board, and
all goal frames. Every profile costs exactly 21. The tuples remain
separate by price multiset, and each run is a labelled subgroup action
at its exact shortest price.

The DP tracks the four price multiplicities and the named-center
palette orbit. The number of prefix multiplicity vectors is 276.
Summing over the two starting boards and dividing by target orbit size
gives a tuple upper bound on distinct full states. Across the 24 slices
the five-profile sum ranges from 448.63% to 453.34% of a slice.
This exceeds the population and therefore provides no coverage guarantee
or useful whole-slice veto. Many tuples may reach the same full state.

Run `python3 -B global_checker_observed_price_profiles.py` in
lower/h200. The script also compares shallow two- and three-run
profiles with direct labelled enumeration. The recorded run took
about 10 seconds. Exact counts are in
results/global-checker-observed-price-profiles.json.

The five positive orbits establish membership for those particular
states only. A scalable route would need a target-dependent choice
of the subgroup actions and a proof that their full-site products
cover the required states. This price-only projection does not supply
that choice. The numerical census remains native.
