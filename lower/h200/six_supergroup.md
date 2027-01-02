# One translated ball lookup for cases 31 and 32

Run `python3 -B lower/h200/six_supergroup.py` to check the two targets,
or `python3 -B lower/h200/six_lifts.py` to reconstruct the order-six queue,
check their IDs and survey the full monochromatic population. The inputs
are local. Neither command modifies a ledger.

## Why the larger group works

Write S for solved and K for its stabilizer of order 48. For a target t
whose center triples are monochromatic, F(t) permutes the edge labels,
the center colors, and the six corner pieces with their poses. Its
corner lookup takes each cyclic shift of a solved four-site block to
the same shift of the corresponding target block. It commutes with
turns and frame rotations, and takes S to t. Products and inverses of
these left relabelings are determined by their values on S. K acts by
conjugation on them, since K fixes S and permutes the generators.

Let L consist of the relabelings for the 96 ordinary symmetry images of t.
The twelve pure recolorings form a subgroup P. Under the ordinary
quotient P K, L gives eight potentially different comparisons. Explicit
multiplication for each of IDs 31 and 32 verifies that

* H = F(t)⁻¹ L is a group of order 96 containing P.
* L is inverse-closed, disjoint from H, and equals both F(t) H and H F(t).
* K normalizes H and L.

Thus J = H K has order 4,608. The target translation normalizes J and
its square lies in H. In particular it induces a well-defined involution
on the J-orbits. For x reached from solved, comparing F(t) x with a
solved-ball row modulo J tests exactly the union of the eight ordinary
comparisons. Indeed H F(t) is L, and K permutes L by conjugation.
The same holds after a middle turn since the translations commute with
turns. A J-quotient BFS is valid because J maps turns to turns and the
translated comparison is independent of representative. Any recovered
path must still be transported back and replayed on the original target.

## Equality of distances

Let d be the ordinary face-turn distance between two rows, and let
d_J be distance in the quotient. Each edge in the quotient lifts from
any chosen representative by transporting its move through J. Thus
quotient distance equals the minimum ordinary distance between the
two orbits. Since K fixes S and permutes L, the two orbits are
J S = H S and J t = L S. Every h in H is a turn-commuting bijection,
so applying its inverse to both endpoints gives

    d_J([S],[t]) = min_{h in H, l in L} d(h S, l S)
                 = min_{u in H⁻¹ L} d(S, u S)
                 = min_{u in L} d(S, u S).

The last step uses H⁻¹ L = L, checked by explicit multiplication.
The rows L S are precisely the 96 ordinary symmetry images of t.
Moving each symmetry to the other endpoint turns the last minimum
into the minimum of d(f,t) over all twelve solved frames f. This is
the original puzzle distance, so enlarging the solved orbit cannot
create an artificial shortcut for these targets.

## Guards and planted crossings

For both targets and all elements of H and L, the script checks legal
corner rows, bijections on the 24 oriented corner blocks, even edge
permutations, constant images of equal-color center triples, bijections
within each center palette, and two-sided translation inverses. Every
move and goal rotation must carry each corner block to a cyclic shift
of another block.

For each target the test applies the word `02581934c` directly to solved
and independently to the target. It plants the latter endpoint, then
repeats with one additional turn `6` on the target side. The eight
ordinary images of each planted endpoint must be distinct and collapse
to a single J key. Once the left endpoint is canonicalized, the reduced
test must recover exactly the zero-turn crossing in the first case and
exactly turn `8` in the second. Neither control matches if only the
ordinary key of that single translated probe is tested. These are
artificial membership tests, with no claim that the planted endpoints
belong to the radius-three ball.

## Counts and limitations

Burnside averaging over H K gives 242,380,800 fixed even edge rows
counted with multiplicity, or **52,600 edge orbits**. Averaging instead
over L K gives 2,230,272 / 4,608 = 484 edge orbits fixed by the induced
involution. The second identity follows because each invariant orbit
contributes its size times its stabilizer order to the coset sum.

The two targets share H, and differ by flipping every corner. They can
share a transition graph, a solved ball, and the center calculations.
After a lookup for 31, change just the corner for 32 and renormalize
under the tied edge stabilizers. The flip itself lies outside H.

The saving is in comparisons and graph size. **An eightfold reduction
of the full BFS shell size does not follow.** The J-stabilizer of solved
still has order 48. Both quotients gave shell sizes 1, 1, 6, 56 through
radius three. The program checked all 1,088 zero- and one-turn probes
there against the ordinary eight-lift union separately for each target.
No conclusion about distance 24 follows from these checks.
