# Diagonal quotient of the six-run atlas

Fix the edge, A-side palette, frame 0 and ABABAB order from the
shared-six atlas. This construction uses all 128,056 recorded five-run
prefixes, including prefixes with nonfree B palettes. It searches no
additional prefixes.

## Exact transfer rule

Let G be the common faithful 11,520-element corner group of the two
checkerboard cores. The B core also gives a permutation of the B-side
center sites, denoted rho(g). The code checks equality of the two corner
groups and uses the native group tables.

A target with B palette y and corner action g has normalized key

    q = y rho(g)^-1.

The map (y,g) to (q,g) is bijective on the balanced palettes times G,
including nonfree palettes. Every q therefore represents 11,520 distinct
physical states, one for each g. This quotient does not identify different
physical states in the count.

For a recorded five-run prefix, commute the final B trit ahead of its
B core, keeping its price charged with that core. Let P be the prefix
corner action, z its B palette after the trit, p the price of its first
five runs, and n the last trit. This recipe has normalized key
q = z rho(P)^-1. To reach a target (q,g), the last core is uniquely
P^-1 g. The target is certified exactly when some recorded recipe for q
has

    p + d_B(P^-1 g,n) <= D.

The implementation ORs the shifted price balls for all recipes with
the same q. It counts each g once. Different q's are disjoint.
The zero bits in each shifted union, and all unrepresented q's, are
the exact complement of this recipe language.

## Results and scope

| Budget | Distinct states | Complete normalized keys | Nonempty keys | Remaining |
|---|---:|---:|---:|---:|
| 21 | 15,856,667 | 3 | 49,324 | 4,241,935,333 |
| 23 | 118,001,676 | 436 | 86,022 | 4,139,790,324 |

The denominator is 369,600 × 11,520 = 4,257,792,000 states in this
fixed-edge, fixed-A-palette region. A complete normalized key is a
diagonal fiber across different physical palettes and corners, not
a complete physical palette. The 23-turn coverage is 2.7714% of this
region. The source ledger's 136,579 states are included. The additional
117,865,097 states are distinct relative to that ledger only.
Historical overlap is unknown.

The rule uses 127,727 cost-deduplicated recipes. Native processing
used 69,161 shifted masks and 64,397,448 group translations. The
all-in run took 7.45 s, including 3.625 s setup and 2.46 s native
execution. The source endpoints were all checked for membership at
their recorded budget. An independent direct-core audit checked 32
quotient buckets and dual-replayed 32 words, including nonfree cases.

This is a native computation conditional on the physical group and
legal-product premises. It does not prove the full named slice or
global diameter. In particular, 283,578 normalized keys have no
recorded recipe at all. A new prefix can supply only one normalized
key. Even perfect pricing of the existing keys cannot cover them.
At least 369,164 additional keys are needed for the full region at 23.
This is a necessary condition, not a sufficient construction.

## Reproduce

    python3 global_checker_six_diagonal.py
    python3 global_checker_six_diagonal.py --execute
    python3 global_checker_six_diagonal_audit.py
    python3 global_checker_six_diagonal_audit.py --word Q G 23

Q is the little-endian two-bit encoding of the normalized 12-site
palette. G is the zero-based B-core corner index. The audit command
reconstructs a solving word when one of the recorded recipes covers
the target. The counts file stores Q and the two distinct-corner
counts, with a SHA-256 in the JSON. The native program has an explicit
70-million-translation cap and a 60-second timeout.
