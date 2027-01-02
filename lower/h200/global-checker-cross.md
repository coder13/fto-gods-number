# How much does a choice of finishing faces buy?

Our eight-turn middle search gives **at least 114,911,991,775,384,094,950
distinct positions solvable in at most 23 turns** when we allow either
checkerboard to finish. This accounts for 0.36586699% of regular FTO,
a 56.83% increase over the [one-direction guarantee](global-checker-cells.md).
We count ordinary positions with like-coloured centres interchangeable and
12 solved frames identified. The [computation](results/global-checker-cross.json)
is partially formalized in Lean.

| Quantity | Positions |
|---|---:|
| Full space | 31,408,133,379,194,880,000,000 |
| One direction, lower bound | 73,272,526,161,840,415,181 |
| Both directions, first lower bound | 113,144,057,979,974,700,746 |
| Both directions, after choosing which blocks to count | **114,911,991,775,384,094,950** |
| Outside the final guarantee, at most | 31,293,221,387,419,495,905,050 |

Each row for both directions replaces the preceding guarantee. An
individual solution might be shorter. These counts leave the
[family ledger](results/global-frontier-snapshot.json) at 11,884
complete named families and give no evidence that any particular
scramble requires 24 turns.

The [edge setup and capacity analysis](global-checker-limits.md)
accounts for the skipped alignments and bounds what this method can
achieve if it keeps just one occurrence per key.

## Why the two searches can be combined

A scramble in the first search starts on the four faces A, uses a
middle of at most eight turns, and ends on the complementary four
faces B. We use A = {0, 1, 2, 5} and B = {3, 4, 6, 7}. Reversing the
scramble and inverting each turn gives a solution. An actual symmetry
of the puzzle exchanges A and B, fixes solved and preserves lengths
and free frames. It maps faces 0 through 7 to 3, 4, 7, 0, 1, 6, 5, 2.
It produces a second collection of the same size.

The question is how many positions can belong to **both** collections.
We bound that intersection without listing the positions or assuming
the two searches are independent. For each prefix, allow every possible
B finish, even one that breaks the budget. This enlarges the collection
to a union of whole B blocks. Call that union the hull F. Let F′ be
the swapped hull. These larger sets are used only to bound overlap.

A B block contains 933,120 positions modulo frames. They consist of 81
rotations of triples of edges and B centres (the trit settings) times
11,520 corner actions coupled to the A centres. The corresponding
A actions affect B centres. In the [key count](global-checker-cells.md)
each retained key gives 81 disjoint B blocks, one for each first
trit setting. Through depth eight the size of F is therefore

    H = 2,123,931,843,684 × 81² × 11,520 = 160,532,545,840,251,540,480.

## One operator controls all the intersections

Temporarily work in oriented coordinates. Write G for the corner group,
g = 11,520 for its size, and T and V for the accompanying actions of
the B and A corner factors on A and B centre slots, respectively.
Use right actions throughout. Fix a physical edge permutation and
one orbit U and W of each centre row under T and V. Call this set of
positions a sector. Choose rows u in U and v in W. Sample s,t,y
independently and uniformly from G. The following coordinates give
every position in the sector equally often.

    A centres = u T(s)      B centres = v V(t)      corners = y

This uses the [ordinary position count](BODY_CENSUS.md). Each row has
a constant number of lifts in its orbit even when its stabilizer is
nontrivial. Each sector has g |U| |W| positions. After the sector sums
we divide by 12. Frames act freely on edges and the swap permutes the
sectors. The [tests](global_checker_cross_test.py) check the action of
the swap and frames on the two corner subgroups.

Because F contains whole B blocks we may undo y by its pure B corner
action. Its indicator becomes f(s y⁻¹, t). For F′ the A corner action
instead gives f′(s, t y⁻¹). Put i = s, j = t y⁻¹ and r = y⁻¹. These
are again independent uniform coordinates. The overlap density is
the uniform inner product of f′ with P f, where

    (P f)(i,j) = average over r in G of f(i r, j r⁻¹).

The useful fact about this operator is that **on mean-zero functions
its norm is 1/5**. A proof follows below. If p and q are the two
densities in this sector, subtract the constant functions p and q
and apply Cauchy–Schwarz. The intersection density is at most

    p q + √(p(1−p) q(1−q)) / 5
    ≤ (p+q)/10 + 2(p²+q²)/5.

The second inequality uses twice the geometric mean at most the sum,
first on the two variances, then on p and q. Let D be the sum of
sector sizes times p², divided by 12. The swap gives the same sum
for q². Summing the bound yields

    |F ∩ F′| ≤ (H + 4D) / 5.                                    (1)

This holds also for any subcollection of whole blocks and its swapped
copy, with that subcollection's H and D.

## An integer certificate for the norm

P is self-adjoint because the inverse step has the same distribution.
Two steps have displacement (x, j⁻¹ x⁻¹ j) with x,j independent uniform.
For steps a,b take x = ab and j = a. For four steps a,b,c,d set

    x = abcd,       u = ab,       k = a c⁻¹,       j = k⁻¹ u a.

This change of variables is bijective. The inverse is

    a = u⁻¹ k j,    b = a⁻¹ u,    c = k⁻¹ a,      d = c⁻¹ u⁻¹ x.

The four-step displacement in the second coordinate is exactly

    a⁻¹ b⁻¹ c⁻¹ d⁻¹ = j⁻¹ x⁻¹ (u k⁻¹ u⁻¹ k) j.

The commutator in parentheses is independent of x and j. Its law is
unchanged by conjugation. If K averages right multiplication by that
commutator and K₂ acts only on the second coordinate, this gives
P⁴ = P² K₂ = K₂ P². The second equality follows because K commutes
with every right translation. On a mean-zero P-eigenvector with
nonzero eigenvalue λ we obtain K₂ f = λ² f. Each row of this f has
mean zero in the second coordinate, since the row average of P f
equals the global average of f.

It suffices to bound K on mean-zero functions on G. Write C(z) for
the number of pairs giving u⁻¹ v⁻¹ u v = z, which has the same law
as the commutator above by replacing u with u⁻¹. A fixed u contributes
only when u and u z are conjugate. It then contributes the centralizer
size g divided by the size of the conjugacy class of u. This determines
C by counting on the 23 conjugacy classes. Its sum is g².

For class representatives aᵢ build the integer matrix

    M[i,j] = sum of C(z) over z with aᵢ z in class j.

It represents g² K on functions constant on conjugacy classes. With
the identity class first, put e = (g−1, −1, …, −1). The [matrix](results/global-checker-cross.txt)
satisfies the exact integer identity

    ∏ (M − (g/d)² I) e = 0,    d in {5,6,8,9,10,15,18,24,30,40,45}.

The factors commute. The native program constructs M on 12 centre
sites. Python rebuilds it from the 24 corner sites using the opposite
generators. Lean checks the polynomial by kernel reduction. To pass
from class functions to all mean-zero functions, translate the centred
point mass e by each element of G. Left translations commute with K
and these translates span the mean-zero subspace. Thus the same
polynomial kills that entire subspace. All possible λ² above are
at most 1/25. The finite-dimensional spectral theorem gives the bound.

For sharpness, G permutes six pairs of B sites. Let w(i,j) be the
product of (6 times the indicator that i fixes pair zero, minus one)
and the corresponding expression for j. The test enumerates every
r and every possible pair of preimages of zero, checking P w = w/5
with integers. A stronger estimate would have to use some structure
of the actual sets being counted.

## Bounding the squared densities

For each free aligned edge class and A orbit U, let m be the number
of distinct normalized middles after the same reductions as the
one-direction count. Put h = g/|U|. Denote their B permutations
by v₁,…,vₘ. A fixed edge row in the class specifies the left trits,
right trits b and frame uniquely. Choose the orientation with that
frame removed. The B rows available from middle i lie in

    Rᵢ(b) = { S V(z) vᵢ b | z in G },

where S is the solved B row. The original normalization can multiply
vᵢ on the left by an element of V(G), which merely permutes z. Each z
has a distinct B row and contributes one key. The A component remains
in U, since the right trits leave A alone and the first trits fix its
solved colours. Restoring a frame only permutes orbit names.

Put lᵢ(W,b) = |Rᵢ(b) ∩ W|. At the fixed edge, each key contributes
g positions before the length cutoff. Hence

    p ≤ (Σᵢ lᵢ(W,b)) / (|U| |W|).

Squaring this and applying (Σ lᵢ)² ≤ m Σ lᵢ² bounds the contribution
of this sector to D by

    g |U| |W| p² ≤ (m h / g) Σᵢ (g/|W|) lᵢ(W,b)².

For a B permutation v define

    S(v) = Σ_W (g/|W|) |{ S V(z) v | z in G } ∩ W|²,
    T(v) = Σ_b S(v b).

Here S(v) and T(v) are scalar scores. The left trits give a factor
of 81 and T(v) already sums all 81 right choices. For each aligned
edge representative let μ be its number of distinct edge classes
under simultaneous rotations. These rotations conjugate the trits,
preserve the two corner groups and permute centre orbits by site and
colour changes. The bound is unchanged across each such orbit.
The 12 physical frames cancel the division by 12. We conclude

    g D ≤ 81 Σ_groups μ h m Σᵢ T(vᵢ)
        = 81 × 230,130,697,894,368,270,336.                       (2)

### Computing the scores

The B action preserves the six pairs labelled in site order by
(0,1,2,3,4,2,3,1,5,0,4,5). The program checks that all g distinct
actions are even on the sites and induce even permutations on pairs.
There are exactly (6!/2) × 2⁵ = g such permutations, so this
characterizes V(G). All middle permutations on this side are even.

We can identify a left coset V(G)v by the pairs pulled back along v
and the parity of their labels in order of first occurrence. If the
invariants agree then the quotient preserves the pairs, induces an
even permutation of them and is even on sites. This gives 20,790
left cosets. S(v) is also invariant under right multiplication by
V(G), which permutes rows within each W. Only 20 double cosets
remain. T(v) takes 30 distinct values. The direct control recomputes
all 20,790 scores using 239,500,800 row images and tests all
1,683,990 trit lookups by subgroup membership.

## Applying the budget

Equations (1) and (2) give an integer upper bound of
33,400,994,343,706,129,616 on the overlap of the full hulls.
Subtracting it from twice the one-direction guarantee already gives
113,144,057,979,974,700,746 distinct short positions.

We can get more by choosing which blocks to include. A retained
block with b affordable B finishes contributes 2b positions to the
sum of the two directions, but costs 933,120/5 in the first term
of (1). The second moment can only decrease when blocks are removed,
so we keep its original upper bound. In units of fifths of a position
the contribution to retain is

    max(0, 10 b − 933,120).

A radius-six ball has 63,777 positions and a radius-seven ball has
283,888. Thus we use a prefix exactly when it leaves at least seven
turns. For each key choose a single occurrence at the earliest
middle length d. Sum the positive contributions over its 81 first
trit settings, using the actual first corner action and giving the
last subgroup all remaining turns up to 23.

At length d each normalized middle supplies the same multiset of
g weights. Normalization can permute which corner action supplies
which key. We therefore use the k smallest weights in the entire
multiset for the k new keys. The [auditor](global_checker_cross.py)
also obtains this lower bound by charging k times a threshold and
subtracting every shortfall below it. The two calculations agree on
every level. If L* counts the short positions and H* counts the
retained hull on one side, they give

    10 L* − H* ≥ 581,032,384,755,199,582,350.

H* includes every B finish of each retained prefix. The swapped copy
uses the identical selection transported by symmetry. Reapplying
(1) with H* and using (2), the number of distinct short positions is
at least

    ceil((g × 581,032,384,755,199,582,350 − 4 × 81 × 230,130,697,894,368,270,336)
         / (5 × g)) = 114,911,991,775,384,094,950.

## Reproduction and formal status

From `lower/h200` with a C++17 compiler and Python 3, run

```sh
python3 -B global_checker_cross.py
python3 -B global_checker_cross_test.py --full
cd ../../lean
lake build Fto.Lower.GlobalCheckerCross
```

The default test omits the two eight-turn middle enumerations.
Both modes check the native score table directly, verify the
one-direction pricing from the move tables, compare the matrix and
prices against Lean and reject three deliberately damaged reports.
The full test requires the optimized and direct middle enumerations
to match the [saved output](results/global-checker-cross.txt) byte for
byte. The two variants share the model and grouping code. To rebuild
the earlier key totals, follow the [one-direction verification](global-checker-cells.md#verification-and-reproduction).

[GlobalCheckerCross.lean](../../lean/Fto/Lower/GlobalCheckerCross.lean)
proves the group change of variables, the four-step identity, the
integer polynomial on the supplied matrix, a sum-of-squares bound,
the sector arithmetic given the norm inequality, block selection
and the final conditional totals. The native census, identification
of the class operator with that matrix, passage to the full function
space, spectral argument and correspondence with physical sectors
are still outside the Lean proof. This is a research result with
a reproducible computation. The exact diameter remains open.
