# Two ways into the same finishing block

We can guarantee solutions of at most 23 turns for **116,531,917,796,031,839,108**
regular FTO positions, about **0.371025%** of the space modulo the 12
solved frames. This computational result combines two improvements to
the [opposite-finishes calculation](global-checker-cross.md). We use
the same middle scrambles through length eight.

| Calculation | Distinct positions covered, at least |
|---|---:|
| Previous guarantee | 114,911,991,775,384,094,950 |
| Keep a second route where possible | 115,699,951,143,275,365,488 |
| Group twelve related first-corner choices | 115,443,649,933,799,673,958 |
| Both techniques, choosing the stronger count at each length | **116,531,917,796,031,839,108** |

The last row improves the guarantee by 1.41%. All four counts overlap.
Of 31,408,133,379,194,880,000,000 positions at most
31,291,601,461,398,848,160,892 lie outside this guarantee. No distance
is inferred for a position outside it.

For just the order AB, we also get **570,334,520,438 entire B blocks**
of 933,120 positions apiece, up from 503,268,230,311. The number of
blocks is a separate lower bound within the same construction. Each
block couples corner turns to changes of the A centres. A named family
instead keeps *all* edges and centres fixed as the corners vary.
We credit no new named families to the [global ledger](results/global-frontier-snapshot.json).
The lower bound on God's number stays at 23.

## How the second route fits

Use right actions as in the [key count](global-checker-cells.md).
Let G be the group of 11,520 corner actions. V(c) is the accompanying
action on B centres of an A corner turn sequence with action c.
T(c) is the corresponding action on A centres of a B sequence.
The B finishing group is a direct product of G with the 81 settings
of its four independent triple rotations, which we call trits.

Use only free edge alignments. The aligned version of a middle M is
m = M (b r)⁻¹ with b a B trit setting and r a final frame. Write m₀
for its corner action. For a first corner c, a free aligned edge
class and the two rows

    X = u T(c)⁻¹,     Y = S V(c) v

identify a key. Here S is the solved B row, u the A row of m after
undoing its corners with T, and v its B site permutation. For a fixed
aligned left trit the key identifies a full B block. All 81 aligned
left trits occur as the physical first trits vary. This correspondence
can be different for different middles.

Choose the origin of that block with solved corners and with its
aligned right trit equal to the identity. To get M out of its final
frame we have M r⁻¹ = m b. Thus the point where the finishing turns
start has coordinates

    (c m₀, b).

Undoing this point restores X and Y and the fixed aligned edge row.
The first trit fixes its own solved centre colours. Its only effect
here is to select which block we entered. Conjugating the finish by
the frame permutes its allowed generators.

As before write u = w T(h) with w a representative of the A orbit,
let J stabilize w and put c = z s h with s in J. Choose h so that
p = V(h) v is lexicographically least among V(J) V(h) v. For fixed z
all admissible second rows and their points of entry are

    Y = S V(z) V(s) p,     entry = (z s h m₀, b).

Store p and (h m₀, b). Within each edge class and A orbit, retain
the earliest length of p, including all distinct entry coordinates
at that length. For a new key take the first entry and a farthest
distinct entry from it at the same length, if one exists. Break ties
in order of p then stored entry. Each fixed p, stored entry and
second row determines at most one s because S V(c) is injective.
The A representatives are the lexicographically least rows in their
orbits. This detail makes tie choices independent of DFS order.

When comparing two entries the common left factor z cancels. A
different representative z s₀ of the first row permutes the s values
and leaves all relative placements unchanged. The same is true under
the twelve simultaneous colour changes below. This lets the program
compute a separation histogram with the original compressed key scan.

Of 2,123,931,843,684 keys, **67,190,253,444** had two distinct entries
by this rule. The resulting hull of whole blocks is unchanged. For a
fixed p the available keys over all z depend only on p and w. Hence
the old upper bound on the sum of squared sector densities still holds.

## How much of a block do we get?

Write Bᵢ for the size of a radius-i ball about any entry. For separation
at least k, let C(k,i,j) be the largest possible size of the intersection
of two balls with radii i,j. We computed this [table](results/global-checker-profile.txt)
by counting x with cost(x) ≤ i and cost(y x) ≤ j for each displacement
y of cost at least k. Rotating y preserves the counts. Replacing y
by its inverse transposes the two radii by the substitution x ↦ y x.

The [profile builder](global_checker_profile.cpp) visits 39,464
representatives. For each of the 144 radius pairs, the sum over
all 933,120 displacements must equal Bᵢ Bⱼ. The builder checks this,
the two marginal distributions and a direct scan using generator
sequences at every separation. It also reproduces the earlier
[complete-pair counts](results/global-checker-pairs.txt).
For example two distinct radius-eight entries cover at least
2 × 764,355 − 667,507 = **861,203** positions. If the separation
is at least four the guarantee rises to **887,868**.

To count just AB, value a block with u covered points at u. To
combine both orders use V(u) = max(0, 10u − 933,120) as in the
[sector bound](global-checker-cross.md). This allows dropping
blocks whose contribution would be negative. In either case, choose
nonnegative rates a(k,i) satisfying every inequality

    a(k,i) + a(k,j) ≤ V(Bᵢ + Bⱼ − C(k,i,j)).

A singleton gets V(Bᵢ). The pair rates start at half of the diagonal
bound, rounded down, and are reduced to satisfy all mixed pairs.
The program checks every inequality. These rates work for **any**
matching of the first trits on the two routes. We can add them
separately without identifying the matching.

## Why we can count twelve corners together

For each even relabelling ρ of the B colours there is exactly one
γ in G with S V(γ) = ρ S. For every middle, replacing c by γ c
maps its key by the same bijection

    (X,Y) ↦ (X T(γ)⁻¹, ρ Y).

The entry acquires the common left multiplier γ. Thus the equality
of keys, first length, chosen occurrences and separation are preserved.
The twelve corners in a left orbit always have the same role. Their
costs can differ. Add their cost histograms before optimizing.
The direct construction in [Python](global_checker_arrivals.py)
recovers 960 such orbits with only **43 different histograms**.

For each middle length d the roles are unused, single, or paired
at one of eleven separations. Divide the demand for each role by
twelve, counting both occurrences of a pair. Each middle supplies
one copy of each of the 960 groups. For a group with histogram h,
its credit in role j is the sum over first costs i of hᵢ times the
role's rate at radius min(11, 23−d−i). Unused groups earn zero.
For whole blocks use one route per key and a rate of one exactly
when the radius reaches eleven. The result can also be checked by
sorting and taking the required number of cheapest groups.

Given prices Pⱼ for roles and credit W(x,j) for group x, **any**
assignment meeting demand earns at least

    Σⱼ demandⱼ Pⱼ − Σₓ maxⱼ(Pⱼ − W(x,j)).

This follows by charging the actual role and subtracting its maximum
possible shortfall. A small integer transportation problem finds
prices. The [test](global_checker_arrivals_test.py) recomputes the
guarantee without relying on that optimizer. Through length five
the bundled single-route estimate is at least as strong. We use
the paired rates at lengths six to eight. Different first lengths
refer to disjoint keys.

The net credit summed over lengths is 589,132,014,858,438,303,140.
Writing D for the sector second moment, the prior overlap inequality
gives at least (net − 4D)/5 positions across both orders. Substituting
11,520 D ≤ 81 × 230,130,697,894,368,270,336 and rounding up gives
the final row of the table.

## Checks and limitations

Run from `lower/h200` with Python 3 and a C++17 compiler.

```sh
python3 -B global_checker_arrivals.py
python3 -B global_checker_arrivals_test.py
python3 -B global_checker_arrivals_test.py --full --direct
```

The default test checks the [saved prices](results/global-checker-arrivals.json),
four corrupted inputs, 80 small exhaustive assignment problems, 11,664
physical controls and both middle generators at depth four. The controls
construct related entries with independent first trits and frames,
then replay to a common endpoint. The full test rebuilds the overlap
table and repeats the depth-seven and depth-eight enumerations. The
direct option includes a second DFS without the initial rotation
reduction. Both enumerations share the key compression. At length
four all 369 groups also pass an uncompressed check. At length eight
the uncompressed control samples 11 groups with 9,610,008 raw keys.

From `lean` run `lake build Fto.Lower.GlobalCheckerArrivals`.
The [Lean file](../../lean/Fto/Lower/GlobalCheckerArrivals.lean)
checks the group identities, two-entry pricing, the price inequality
and conditional arithmetic for both results. The native census, the
interpretation of the physical coordinates, and the analytic sector
estimate remain external obligations. This is research evidence for
coverage, with no claim of an end-to-end Lean proof of God's number.

The [capacity calculation](global-checker-limits.md) explains why two
routes alone cannot finish the global search. Even doubling the
one-route ceiling leaves the two opposite orders below 27.63% for
arbitrary middle lengths. The next question is how to handle many
possible arrivals using shared structure.
