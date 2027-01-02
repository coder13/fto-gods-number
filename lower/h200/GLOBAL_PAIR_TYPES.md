# Where inversion stops helping

The new [schedule](global_pair_select.py) removes **257,076,664,662**
whole centre templates from a two-direction search. The previous
[edge pairing](GLOBAL_INVERSE.md) kept 49,963,930,438,166 templates.
The new count is **49,706,853,773,504** before any coverage credits.

There is also a limit. This count is minimal among symmetry-invariant
selections of whole [palette templates](GLOBAL_PALETTE.md) required to
intersect **every labelled permutation or its inverse**, without a move
limit. The limit is specific to this scheduling rule. A proof using the
23-turn cutoff, alternative solutions, or another family structure could
do better. No new states are credited by these counts.

## The extra choice

A palette template specifies the edges and two partitions of twelve
centre sites into four triples. The colours of the triples and the corner
configuration are free. Scanning a template means retaining every matching
solution, recording its actual start and the start recovered in the
reverse direction. Stopping after one hit per start can lose reverse hits.

Let H be the four home triples of one alternating face class. A labelled
permutation f moves each site to its source in solved order. Its forward
triples are X = f⁻¹(H), and the reverse triples are Y = f(H). Compare
H with X by recording the sixteen sizes of intersections of their triples.
Renaming the rows or columns is free. The resulting matrix up to such
renamings is the **type** of X.

In the inverse direction the matrix transposes. Indeed f bijects each
cell with its transposed cell. There are 2,008 distinct ordered matrices
with these row and column sums. Exhausting them gives twelve types, each
unchanged by transposition. Therefore X and Y have the same type. This
argument applies separately to the two alternating face classes.

On a self-inverse edge class, returning the inverted edges to the chosen
representative sometimes exchanges face classes. If the edge stabilizer
cannot already exchange them, a template of types (i,j) must then invert
to one of types (j,i). For i different from j we may keep the less
expensive side, breaking ties by type order. Equal types stay in the scan.
The actual implementation applies the same minimization to all edge pairs.

| Edge case | Edge pairs or singletons | Old templates | Retained templates |
| --- | ---: | ---: | ---: |
| Distinct inverse edge classes | 205,509 | 48,647,213,887,626 | 48,647,213,887,626 |
| Self, chosen transporter preserves face classes | 2,998 | 663,685,048,174 | 663,685,048,174 |
| Self, chosen transporter exchanges face classes | 2,872 | 653,031,502,366 | 395,954,837,704 |

The last two row sizes depend on the choice of transporter when both
kinds exist. The savings are independent of that choice. Exactly 2,803
edge classes improve. [Full counts](results/global-pair-types.json)

## Why this exhausts that particular idea

There is a converse. Given *any* X and Y of one type, some even site
permutation f sends X to H and H to Y. Here is a small certificate for
all 48,234,610 ordered pairs within the types of one face class.

1. Choose one reference partition R per type. For every partition X,
   construct an even permutation U(X) preserving H and sending R to X.
   A traversal using even products of swaps within and between triples
   reaches all 15,400 partitions from the twelve references. Each map is
   checked directly.
2. For every R, construct an even permutation V interchanging R and H.
   First take any even map q sending R to H. Its image q(H) is in the
   same type. Postcompose q with the inverse of U(q(H)).
3. Apply U(X)⁻¹, then V, then U(Y). This composition has precisely the
   two required images and is even.

The all-zero-or-one matrix does not split by parity. Simultaneously
permuting its four row and missing-column names permits both signs on
the twelve off-diagonal cells. [Construction and checks](global_pair_bridge.py)
and [map digest](results/global-pair-bridge.json).

The edge permutation and the two even centre permutations are independent
when length is unrestricted. The [reachability check](body_census.py)
constructs a three-cycle supported on each factor of the body, then
verifies all 220 supports by conjugation. Both orientations follow by
inversion. Three-cycles generate the alternating group. Corners are
unrestricted in a template.

Consequently, at a fixed edge row and a fixed ordered pair of types,
*every* forward template can pair with *every* reverse template in the
corresponding group. The two maps can be chosen independently. After
taking symmetry orbits this remains true, since each side can be placed
at the chosen edge row or its inverse. A schedule omitting one template
on each side misses the permutation constructed from just those two
choices. Hence at least one side must be kept in full. When a group
pairs with itself even a single omission misses a possible pair.

The [census](global_pair_types.py) counts the templates in each group
by averaging the number of fixed partitions over the stabilizer of the
edge row. For a face-class exchange, one partition determines the other
and the square must fix the first. For a preserving action, the fixed
counts multiply. This reproduces both earlier totals before taking the
minimum in each pair. The symmetry that transports inverted edges
exchanges the face classes exactly when its inverse-direction counterpart
does. This is checked on all 576 actions.

## What is verified

[Lean](../../lean/Fto/Lower/GlobalPairTypes.lean) proves the transposed
cell bijection, the composition of the three maps, the whole-side
necessity result given such maps, and sufficiency of retaining one
direction of each scramble and recording both outcomes. The map
construction, counts, and concrete scheduler are native checks. There
is no end-to-end Lean proof of the numerical minimum or of diameter 23.

[Controls](results/global-pair-control.json) compared every start through
depth four from solved against the retained normal scrambles with both
directions. The 4,096 deterministic length-23 trials also checked
symmetry invariance. They include seven cases where a self-inverse
edge class permitted omitting one direction.

From the repository root, using Python 3.10 or newer and C++17, run

```sh
set -eu
(cd lean && lake build Fto.Lower.GlobalPairTypes)
cd lower/h200
work=$(mktemp -d)
for name in types bridge select; do
    python3 -B "global_pair_$name.py" > "$work/$name.json"
done
cmp "$work/types.json" results/global-pair-types.json
cmp "$work/bridge.json" results/global-pair-bridge.json
cmp "$work/select.json" results/global-pair-control.json
```

The regular census regenerates the edge list. The optional `--edges`
argument is for exploration with the output of `global_pair_edges.py`
and assumes that file is trusted.
