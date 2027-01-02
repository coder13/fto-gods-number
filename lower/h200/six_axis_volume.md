# Counting short solutions using two checkerboard subgroups

The [direct union calculation](global-checker-cells.md) extends the
position bound to eight middle turns, recovers solutions and gives
separate limits on any strategy with a fixed final checkerboard.

This is a computational lower bound on coverage of the 23-turn ball.
It counts constructed subsets of the ball rather than enumerating or
classifying the complement. The two bounds below overlap. Neither
should be added to the ledger counts. No lower bound on the distance
of a particular position follows from this calculation.

Run from lower/h200 using Python 3 and a C++17 compiler.

```sh
python3 -B six_axis_volume.py --depth 5
python3 -B six_axis_volume.py --mass --rotate --depth 7
```

The first command directly tests the center keys through five middle
turns. The second uses grouped intersection counts and a separate count
of bodies. Both programs use the 60-site move tables in the repository.
They are standalone computational checks, without a Lean proof of the
enumeration. See BODY_CENSUS.md for the denominators.

## Product of two short subgroups with a middle word

Write permutations on the right, so (xp)[i] = x[p[i]]. Let A be
the class of faces 0,1,2,5 and B the other four. The four A turns
and their inverses generate a subgroup with factors

* 81 trit settings a that rotate four disjoint triples of edges and
  A centers, preserving the solved center colors,
* 11,520 corner actions c accompanied by a permutation V(c) of the
  B center sites.

The four B turns give analogous factors b,d with T(d) acting on A
centers. This is the checkerboard subgroup used in upper/ha.cpp.
Here we build both copies from the native moves. The code verifies
the trit multiplication law, the two commuting factors, all generator
products, and the coupling of the center actions to corners. In
particular T and V are homomorphisms from the same group of corner
permutations. All 11,520 actions give distinct visible corner rows.
Breadth-first search on each product reaches all 933,120 elements.
For both groups the counts at distances 0 through 11 are

```text
1 8 48 288 1728 9896 51808 220111 480467 166276 2457 32
```

Starting at solved, form A(a,c) M B(b,d). Reverse the resulting word
to solve. M ranges over the empty word and short mixed words starting
on B and ending on A. Adjacent repeated faces and descending opposite
pairs are omitted. Any subset of middle words suffices for a lower bound.

For fixed middle length l and first corner action c define W(c,l) by
counting triples (a,b,d) with distA(a,c) + l + distB(b,d) ≤ 23.
This is the convolution of the first histogram at c with the full
second histogram, summed through 23 − l. Write W(l) for its sum over c.
Always W(c,l) ≤ 81 × 933,120.

## Aligning the edges without conflating positions

Let R be the 12 free rotations. On edges choose the minimum of a M b r
over a,b and r in R. Left minimization uses the first occurrence of
each disjoint A triple. Right minimization enumerates all 972 choices.
Keep only classes with a unique minimizer. Uniqueness gives trivial
stabilizer, so for each fixed M the projected edges determine a,b
uniquely modulo R. All rotations normalize the B trits and B corner
subgroup, which is checked on generators.

Let t be the minimizing right action and put m = M t, with t acting
on all sites. The left minimizer only relabels edges. For any product
using M, align its edges by a left A relabeling and a right element of
the 972-element group. The right action removes the original B trits
and any final rotation, and inserts t. The B corner factor moves across
t by conjugation to a new B corner factor d'. Thus the aligned
non-edge coordinates have the following form, with S_A and S_B the
solved center rows and y the endpoint corner permutation.

```text
y = c m_corner d'
A = S_A m_A T(d')
B = S_B V(c) m_B
```

The right alignment is determined by the visible edge row alone.
It cancels any final free rotation. No identification of positions
by arbitrary edge relabelings is assumed. The aligned data are used
only as necessary conditions for a collision. For a fixed M and c,
the original edges recover a,b modulo rotation, and the visible
corners recover d. Therefore all W(c,l) positions for that choice
are distinct.

Normalize A by applying T(y)⁻¹. The resulting pair of center rows is

```text
K(m,c) = (u T(c)⁻¹, S_B V(c) v)
u = S_A m_A T(m_corner)⁻¹
v = m_B
```

In particular K depends on neither trit setting nor d. The direct
program keeps the first occurrence of each exact K per edge class
and adds W(c,l). Its 48-bit keys store all 24 color digits. Hash
collisions are resolved by full equality. Through five middle turns
it counts 80,224,880,523,795,059 distinct positions modulo rotations.

## Avoiding expansion over 11,520 choices of c

Within an aligned edge class, different T-orbits of u cannot collide.
In one such orbit, choose w and write u = w T(h). Set c = z h.
The two rows now read

```text
(w T(z)⁻¹, S_B V(z) p),  where p = V(h) v.
```

Write J for the stabilizer of w in the corner group. Choose the
minimum of V(s)p over s in J by reindexing z. Only one middle is
kept per such normalized p within the group. Reindexing preserves
W(l) though it need not preserve the individual W(c,l).

Two keys from middles i and j can agree only with z_j = z_i s for
some s in J. Substitution gives the remaining condition

```text
S_B V(z_i) = S_B V(z_i) V(s) p_j p_i⁻¹.
```

For every even permutation r on the B sites, tabulate F(r), the
number of z for which S_B V(z) is fixed by r. Build this by grouping
the 11,520 rows into 960 unlabeled partitions. For each partition,
enumerate the 648 even permutations inside its four triples. There
are 368,961 distinct permutations with positive entries. The total
is checked against 11,520 × 648. All generators and rotations act
evenly on each center block.

For each new i, sum F(V(s) p_j p_i⁻¹) over every earlier j and
every s in J, including j = i except for the identity s. This
upper-bounds the number of possibly conflicting first corner actions.
Subtract the sum times 81 × 933,120 from W(l), flooring at zero.
This charges even duplicate conflicts and both directions of
self-collisions. The remaining positions are disjoint by construction.

With --rotate, simultaneously rotate sites and relabel colors to fix
solved. These actions permute turns, preserve the two face classes
and induce an action on edge classes by conjugation. The program
chooses one representative and multiplies only by the number of
**distinct** edge classes in that orbit. Their positions cannot
overlap. This does not require the chosen middle language to be
rotation invariant. The bound can depend on the representative and
order because the conservative conflict charges can differ.

## Counting bodies with one or more short solutions

For this separate bound use **unnormalized** aligned centers, without
looking at y. A still belongs to the same T-orbit as u. Within each
edge and A-orbit group, give each B coloring to only the first retained
middle whose B set contains it. This yields disjoint sets of bodies
even if their allowed corners differ. The B coloring here is the
aligned one. Its value is unchanged by final rotations.

The table of S_B V(c) has 11,520 distinct entries. Thus for a fixed
middle each such coloring determines c uniquely. The table is closed
under the 12 even permutations of its four colors. This is checked
by grouping its members against all 369,600 possible colorings.
There are 30,800 color classes in total and 960 classes in the
table, each containing all 12 colorings. Site permutations commute
with color renamings, so applying v to one representative per class
suffices to mark the classes reached by a middle. This is a batching
optimization. Each of the 12 choices receives its own W(c,l) weight.

For a fixed middle, let Q be the sum of W(c,l) over newly assigned
B colorings. This counts Q distinct covered positions. A common body
already determines a,b and c. As d varies, every aligned A row
arises at most |J| times by orbit-stabilizer, since d ↦ d' is bijective
and S_A m_A has the same orbit as w. Hence these Q positions occupy
at least ceil(Q / |J|) bodies. The body bound sums this quantity
over middles and disjoint groups. It implies at least one supplied
short solution for some corner choice on each counted body. It gives
no assurance that every choice on such a body has a short solution.

## Measured results and checks

The grouped run through seven middle turns yielded these independent
lower bounds. A covered body means **at least one** corner choice
has a solution in at most 23 turns.

| Population | Covered at least | Total | Percent |
| --- | ---: | ---: | ---: |
| Positions modulo rotation | 10,021,778,012,440,981,319 | 31,408,133,379,194,880,000,000 | 0.0319082% |
| Bodies modulo rotation | 1,651,119,893,793,388,035 | 2,726,400,466,944,000,000 | 60.56043% |
| Body classes under 576 actions | 34,398,331,120,695,585 | 56,800,010,473,823,856 | 60.56043% |

The last line rounds the preceding body count divided by 48 upward.
Each symmetry class has at most 576 oriented bodies and each free
rotation class contains 12. The position and body counts apply to
overlapping sets. They should not be summed or interpreted as a
distribution of optimal solution lengths.

The final run took about 85 seconds on one local CPU core. It used
2,832 free edge classes and 66 A-color orbits. It checked 517,480,051
relative permutations on representative classes. The incidence table
for the body bound comprised 183,887 edge and A-orbit groups after
symmetry expansion.

```sh
# Quick regression through three middle turns
python3 -B six_axis_volume_test.py
# Direct through five and grouped through seven, including census checks
python3 -B six_axis_volume_test.py --full
```

The physical control expands short outer factors and short middles,
canonicalizes 60-site color rows over all rotations and checks all
163,305 selected states are distinct. The direct five-turn run also
checked 2,279 sampled keys from full physical states with arbitrary
outer factors and rotations, plus 4,860 left minima against explicit
trit enumeration. The grouped seven-turn test expands the original
11,520 first corner choices for each member of 24 selected pairs
and compares exact multiset intersections to the relative-permutation
formula. Twelve pairs have nonzero intersections. The same check
verifies A-color multiplicities. The tests are reproducibility and
consistency checks. They do not exhaustively replay every counted
word. The grouped counts are conservative and can vary with choice
of representatives. The regression checks the specific enumerations
above, without assuming that two arbitrary constructions are nested.

## Recovering words from a counted family

The count can also guide a membership search. For a requested position
retain its two edge alignments (trit on the left and trit with rotation
on the right). Undo any simultaneous rotation used to select the edge
representative. For each candidate middle in its edge and A-orbit group,
undo v on the aligned B colors. Look up the resulting row among
the 11,520 distinct S_B V(c) rows to recover c, if present. The visible
corner permutation then determines d' and hence d by conjugation.
The two unique edge alignments determine a,b and the final rotation.
Check the total length, the remaining A colors and full physical replay.
Predecessor indices in the two subgroup breadth-first searches suffice to
spell the outer words. The current programs count solutions and discard
paths. They do not implement the per-position retrieval step.
