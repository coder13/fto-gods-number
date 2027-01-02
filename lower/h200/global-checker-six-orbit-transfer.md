# Six-run transfer over a free palette orbit

Fix an edge, a named A-side palette, frame 0 and ABABAB. This
experiment uses the positive five-run prefixes recorded in the 8-tuple,
32-palette atlas. It searches no new prefixes. A free B-core orbit has
11,520 palettes. Each core acts faithfully on corners, and the A and B
corner groups have the same 11,520 labelled permutations.

Let (P) be the prefix corner permutation, (p) the price of its five
runs, and (n) the final B trit. Move that trit ahead of the final B
core, which commutes with it, while charging the pair together. Write
the resulting B palette as (r t_z), where (r) is the orbit
representative. For a destination (r t_y), freeness gives the unique
last core (b=t_z^{-1}t_y). The normalized corner permutation is
(k=P\rho(t_z)^{-1}), and the final corner is (k\rho(t_y)).
Here ρ identifies a B-center core with its corner permutation.
The state is certified at budget (D) exactly when a recorded recipe
with that (k) satisfies (p+d_B(b,n)\le D).

For each (k), OR the destination bits supplied by all its recipes.
Distinct (k)'s yield distinct corners for any fixed (t_y), so the
bit count is the exact union size. The complement consists of the zero
bits, including every absent (k). This statement is exact only for
the recorded recipes and the selected free orbit. Nonfree orbits
require stabilizer choices and are excluded from this experiment.

## Measured region

The input has 128,056 distinct recorded five-run prefixes. Of these,
74,484 are nonfree. Among nine free orbits the deterministic choice
maximizes the number of normalized corner keys, with orbit ID as tie
breaker. The chosen orbit has 13,963 cost-deduplicated recipes and
9,375 normalized keys.

| Budget | Distinct states | Holes | Min / max corners per palette |
|---|---:|---:|---:|
| 21 | 2,845,127 | 129,865,273 | 46 / 1,273 |
| 23 | 19,573,981 | 113,136,419 | 1,153 / 7,935 |

The denominator is 132,710,400 = 11,520 palettes times 11,520 corners.
The source ledger contains 1,799 and 14,382 states in this orbit at
21 and 23. All are included, so the transfer adds 2,843,328 and
19,559,599 respectively relative to that ledger. Historical overlap
is unknown. No palette is complete. Even ignoring cost, at least
2,145 further normalized corner keys are necessary to complete any
palette with this recipe set. The best priced palette still needs
3,585 corners. Adding more bits to the same keys cannot overcome the
missing-key obstruction.

The final run took 9.201 s including setup, mask creation and 32
dual-model replays. Preflight counted 4,621 distinct shifted masks
and 9,969,906 group translations. The separate audit verifies every
recipe's labelled action and price, checks 1,024 random mask-membership
decisions by direct last-core lookup, and dual-replays 32 words.
The native group inventory and physical interpretation are not Lean
proofs. This fixed edge and palette occupy a tiny part of a named slice.
No whole-slice or global coverage follows.

## Reproduce and query

From this directory, with assertions enabled

    python3 global_checker_six_orbit_exact.py
    python3 global_checker_six_orbit_exact.py --execute
    python3 global_checker_six_orbit_audit.py
    python3 global_checker_six_orbit_audit.py --word K T 23

The first command prices the bounded computation. Execution stops if
the translation count exceeds 20 million. The JSON names the gzip
mask and recipe files and hashes their uncompressed contents. Each
mask row is an A-core corner key followed by the 21- and 23-turn
little-endian bitsets written as hexadecimal integers. Bit (T)
denotes the B-core index of the representative's transporter.
Recipe rows contain (k,z,n,p) and the source tuple and five core
indices. The audit command reconstructs a solving word for any
covered ((K,T)); an uncovered result concerns these recipes only.

A whole-slice rule would need a source of prefixes covering all
normalized corners with all destination bits at the charged budget,
and a transfer across edges and fixed-side palettes. Neither has been
established. Stop expanding this same recipe list without such a
mechanism.
