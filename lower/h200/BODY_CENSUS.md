# Body and position census

Run `python3 -B lower/h200/body_census.py` from the repository root.
This is a reproducible integer computation on the native move tables in
`lean/Fto/Data.lean` and the generators in `lean/Fto/Generators.lean`.
It checks the selected catalogue's geometric coverage. Evidence that the
selected positions have solutions must be replayed separately. The numerical
counts rely on the Python implementation and the argument below.

| Quantity | Count |
| --- | ---: |
| Bodies before rotations | 32,716,805,603,328,000,000 |
| Bodies modulo the 12 site rotations | 2,726,400,466,944,000,000 |
| Positions modulo the 12 site rotations | 31,408,133,379,194,880,000,000 |
| Edge classes under all 576 actions | 416,888 |
| Body classes under all 576 actions | 56,800,010,473,823,856 |
| Full position classes under all 576 actions | 654,336,112,126,691,174,304 |
| Selected body classes | 1,438 |
| Selected bodies before rotations, including all images | 100,452 |
| Selected positions modulo the 12 site rotations, including all images | 96,433,920 |

## Why the product counts reachable states

Each turn acts evenly on each of three separate sets of 12 sites.
Using decimal move IDs from the native tables, the following powers move
exactly three sites among all 36 noncorner sites.

| Block | Repeated sequence | Repetitions | Support |
| --- | --- | ---: | --- |
| Edges | 0 3 8 11 | 5 | 25 29 35 |
| Centre colours 36, 37, 38, 41 | 0 3 13 | 280 | 37 39 51 |
| Other centres | 0 1 12 | 28 | 48 55 57 |

Conjugating each word by move sequences reaches all 220 triples in its
block, as checked by breadth-first search on supports. Inversion gives both
orientations. Three-cycles generate the alternating group, so the projected
body action is exactly the product of three alternating groups. For each
centre block, changing the parity of a labelling by exchanging two same-colour
labels leaves its colours unchanged. The body count is therefore
`(12! / 2) × (12! / (3!)⁴)²`.

The three words may change corners. Independently, `model.corner_tree()`
reaches 11,520 different corner rows by words that fix every body site.
The census checks closure of these rows under every turn. For a word
reaching a chosen body, its bijective corner action permutes this set.
Prepending an appropriate corner-only word therefore realizes any row with
that body. Multiply the body count by 11,520 for oriented states.

The 12 site rotations form a subgroup, and no two have the same action on
the 12 distinct edges. They act freely on bodies and on states. Hence one
representative of each rotation orbit of bodies with all 11,520 corner
rows gives a disjoint partition of positions modulo rotations. This does
not imply that arbitrary representative choices are disjoint.

## Burnside computation

For each of the 576 pairs of position and label permutations `(p,c)`, the
action is `s'(i) = c(s(p(i)))`. The script checks applicability to the three
blocks and corner closure. The native table checks in `model.tables()` verify
that moves conjugate to moves and goal frames map to goal frames.

* An edge row e is fixed exactly when `e ∘ p = c⁻¹ ∘ e` on edges. If the
  cycle types differ there is no solution. Otherwise, with mⱼ cycles of
  length j, matching cycles and choosing their starting points gives
  `∏ j^mⱼ mⱼ!` bijections. Exactly half are even. Every matching type here
  admits an odd commuting permutation, either an even-length cycle or the
  exchange of two equal odd-length cycles. Composition pairs the parities.
* On each centre site cycle of length k choose a first colour x from that
  site's palette. Following p forces the next colour to be c⁻¹(x).
  The script checks palette compatibility along every edge of every
  cycle, including when a symmetry interchanges centre blocks. Require a
  return to x after k steps. Dynamic programming adds each choice's colour
  multiplicities to an eight-component vector, capping each at three and
  accepting only the all-threes vector.
* Count fixed corners directly on the 11,520 rows. When the body count is
  zero this factor is immaterial and the program skips it.

Average the fixed edge counts over 576 actions for edge classes. Average
the products of edge and centre counts for bodies and include the corner
factor for full states. The 12 pure rotations already occur in these 576
actions, so there is no further division. Symmetry classes have variable
sizes. A histogram over representatives would need stabilizer weights.

## Limits of the selected families

The script takes the complete image set of each selected body, keys it by
its lexicographic minimum and sums sizes once per key. All 1,438 keys are
distinct. The 100,452 oriented images represent 8,371 rotation classes of
bodies, each with 11,520 corner choices. Together these comprise about
3.07035 × 10⁻¹⁵ of all positions.

Even allowing extra moves to reach this union has a counting obstruction.
A shortest word can be chosen with no consecutive turns of a single face
and commuting opposite turns in increasing face order. Replacing or
deleting repeated faces shortens a word and swapping an adjacent inversion
decreases lexicographic order. Counting words with the allowed adjacent
pairs gives at most 13,602,945,825 words through radius 9 and
29,393,241,312,033 through radius 12. Multiply by 96,433,920 to bound the
neighbourhood size. This is valid after rotation because the starting
union is rotation invariant and rotations conjugate turns to turns.
At most 0.00418% lies within nine extra turns and at most 9.025% within
twelve. This obstruction applies only to routes through this union.

## Lean scope

After building `Fto.Lower.Batch`, run
`lake env lean Fto/Lower/BodyCensus.lean` in `lean/`.
The file also kernel-checks the arithmetic of the population formula.
The identification of that formula with the full legal state space
uses the separate reachability argument and Python checks above.
The kernel-checked theorem `Fto.Lower.BodyCensus.upper_of_product` proves
that a body set and corner set containing the solved projections and closed
under each move suffice for a global bound if every pair has a covered
word by the proposed depth. Its proof uses `batch_iff`. The census does
not discharge these hypotheses for any proposed diameter. To scale beyond
direct enumeration, one can first canonicalize edges, then reduce centres
under the stabilizer of the edge representative. The transporter argument
is in `Fto.Lower.ties`. Even this leaves over 56 quadrillion body classes.
A practical global proof would need further compression or alternative
covering sets, plus a separate lower-bound witness to prove exactness.
