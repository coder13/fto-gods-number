# Priced two-run coverage and a frontier obstruction

This family starts at any of the 12 goal frames, takes an arbitrary
opening of at most D turns, and then takes one A run and one B run, in
either order. The two runs use their actual shortest labelled word prices.
The opening and both runs are charged. All counts below are for literal
named S0 slices, not symmetry classes.

## Exact union for A then B, D = 0 or 1

Write a checkerboard action as core times trit. On S0 only the A core
and B trit act. On S1 only the A trit and B core act. On edges only the
two trits act. On corners the two cores act faithfully through the same
11,520-element permutation group. These are the native factorizations
checked by the endpoint tables.

For an anchor x, let gf be its corner permutation relative to solved,
and let ca be the chosen A-core corner permutation. Put g0 = gf ca.
For each A trit i and B trit j, require
`x[S0] Ac(ca) Bt(j) = z`, the named palette. The B core is free.
The full output corner permutation is g = g0 cb. Store the key
`(output edges, (x[S1] At(i)) Bc(g0^-1))`. The actual output S1 is
the second key component acted on by Bc(g). Thus (key, g) determines
all 60 sites on the fixed S0 slice. Every g has a unique B core
`cb = g0^-1 g`. This establishes disjointness even for nonfree S0
palettes. A record contributes g at budget T exactly when its opening
length plus dA(ca,i) plus dB(cb,j) is at most T. Intersecting the
disallowed g sets across records gives the exact complement in a key.

At 23, depth 0 has 660,648,960 states and depth 1 has
5,945,218,560, a distinct increment of 5,284,569,600. At 21 the depth-1
union has 5,945,217,936 states. Three of the 24 slices are empty. The
ledger audit checks all 516,078 retained keys, all prices and the
624 excluded corner indices at 21 using full-site permutations.
Sampled witnesses also pass the independent physical replay. The
union is exact for this grammar, assuming the native endpoint tables
and exhaustive prefix/core enumeration. Other catalogues have not been
deduplicated against it, so these are not global novelty counts.

## Bound for all openings

For target z, prefix palette x0, A core c and B trit t, count
`C(c,t,L) = #{(i,j) : dA(c,i) + dB(j,t) ≤ L}`, where i is an A
trit and j a B core. For A then B the required prefix palette is
`z Bt(t)^-1 Ac(c)^-1`; for B then A it is
`z Ac(c)^-1 Bt(t)^-1`. For every normalized opening word of length d
and frame with that palette, add C(c,t,T-d). This counts tuples, not
distinct full states, and ignores S1 and edges. It is therefore an upper
bound even when different tuples reach the same state.

The frontier refinement first chooses a representation with shortest
opening among all routes of the allowed total price. Normalize the opening
by same-face reduction and commuting adjacent opposite faces. If an
opening letter on the first checkerboard can commute through all later
opening letters, move it to the end and absorb it into that checkerboard
run. The new run costs at most its old cost plus one. This contradicts
minimality of the opening. Hence the opening's movable final letters
belong only to the other checkerboard.

In the native move graph distinct commuting faces are exactly opposite
pairs, with one face on each board. In a normalized opening, a movable
first-board letter is therefore either the last letter or the penultimate
letter followed by its opposite. The DP excludes both cases. It counts
the remaining normalized spellings by palette, depth and first board.
The palette count for each frame is obtained by its verified color
relabeling of the solved palette. We sum the priced tuples in both
orders. This absorption is valid at every opening limit D and does not
assume a unique representation.

At budget 23 and D=11 the upper bounds range from 97.535149% to
99.964744% of a named slice. Every slice has at least 359,522,608,598,385
states outside this restricted language. D=12 is inconclusive.
At budget 21 and D=14 the range is 87.076378% to 91.280097%, with at
least 88,920,741,683,090,107 states outside the language in every slice.
The bound gives no unrestricted distance lower bound. In particular,
the near-full tuple ceiling at 23 is not evidence of an achievable union.

## Reproduction

Run from `lower/h200` with Python 3 and a C++17 compiler.

```sh
python3 -B global_checker_paid_pair.py --depth 0
python3 -B global_checker_paid_pair.py --depth 1
python3 -B global_checker_paid_pair_verify.py --samples 64
python3 -B global_checker_paid_pair_ledger_audit.py
python3 -B global_checker_paid_pair_unfiltered_bound.py
python3 -B global_checker_paid_pair_frontier_bound.py
python3 -B global_checker_paid_pair_frontier_audit.py
```

The full ledger audit took 13.75 s. The frontier bound took 37.86 s
including compilation, native price tables and projected DP. The
frontier audit independently checks all projected prefixes through depth
3, compares the refined bound with the unfiltered one and checks the
constructive depth-1 union against the bound. Numerical census and price
tables are native computational evidence. No Lean proof of a whole slice
or global coverage is claimed.
