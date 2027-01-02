# Moving solutions between corner assignments

This experiment tests whether one short solution can cover several
corners in a [family](family_wave_reach.md). It has two parts. The first
counts collisions between arbitrary paths. The second uses internal
replacements on real solutions and independently checks the new rows.

## Replacement rule

Suppose a solution is a prefix P, a short segment U and a suffix T.
After P, try another segment V. If U and V leave the same edges and
centre colours at the same sites, there is another starting position
in this family with solution P V T. To obtain that start, apply P U
to the original position, then undo P V. Its corners may differ. The
[Lean theorem](../../lean/Fto/Lower/FamilyRewrite.lean) proves legality,
body equality and the new solution for arbitrary P, U, V and T. Even
when P is long, V needs to match only the body arriving after P.

Two useful examples, in hexadecimal native move indices, are

| U | V |
| --- | --- |
| `5bd179` | `1f953d` |
| `40c240` | `a48ca4` |

Lean checks these equalities for every starting body, even with
distinct centre labels. Following U with the inverse of V in each
pair gives two 12-turn permutations. A separate native-model traversal
from the solved corners using just those two permutations reaches all
11,520 corner assignments. Their repeated use may exceed 23 moves.
The short replacement rule has no extra cost when U and V have equal
length and U occurs in a known solution.

## How often paths agree on the body

The [enumerator](family_wave_collisions.cpp) groups 6,295,329 normal
paths of lengths 0 through 6 by the permutation of the 12 unique edges
up to site rotation. There are 744,401 edge groups. Normalizing the edge
permutation determines the site rotation uniquely, so every pair in a
group has a unique alignment. We do not include colour relabellings.
All comparisons use the same starting body for both paths.

The [312 universal pairs](results/family-wave/universal.tsv) change the
corner permutation while preserving every edge and centre site under
this alignment. All use six turns on each side, and their two rotations
agree. The columns are the first path and rotation, then the second
path and rotation. Python replays the permutations at all 60 sites.
Following the first path by the inverse of the second gives 218 distinct
corner actions. With these actions the numbers of newly reached corner
assignments at one, two and three applications are 218, 9,489 and 1,812.

Other pairs agree only for particular centre arrangements. Let a and b
be the site permutations of two aligned paths. They agree at every
centre precisely when the starting colours are constant on the cycles
of a composed with the inverse of b. Each centre class has four colours
occurring three times each. A cycle longer than three makes agreement
impossible. Otherwise assign each cycle to one colour and decrement
that colour's remaining multiplicity by the cycle length. Counting the
assignments independently in each class gives the number of compatible
centre arrangements out of 369,600².

The [pair histogram](results/family-wave/collisions.txt) starts with
the path count and edge group count. Each subsequent row gives the
longer and shorter lengths, two sorted cycle codes, a flag for different
corner permutations, and the number of unordered pairs. The code is
ten times the number of 3-cycles plus the number of transpositions.
Two minus ones indicate an impossible long cycle. Fixed sites are implicit.

For uniform independent centre arrangements, the weighted count through
six is 4,793,605,966,697,472 / 369,600², or 35,091.22 expected pairs
with differing corner actions per starting body. At most two paths per
pair can benefit. Thus at most **1.115%** of the 6,295,329 paths on
average have such an alternative. This is an upper bound by counting
incidences, with no independence assumption between the pairs. It says
nothing about the proportion among specially selected solutions, under
additional symmetries or at greater depth. Pair enumeration is a native
computation. The Lean replacement lemma does not certify the census.

## Applying the rule

[The search](family_wave_rewrite.cpp) reads the original 1,448 ledgers
and uses the 79 of 82 [priority anchors](results/family-wave/reach-priority.tsv)
present in them. The other three arose in propagation. We try segments
up to six turns in every position of each supplied solution, including
an empty segment. The index stores the exact oriented edge action and
24 centre source indices of each possible replacement. After an edge
match it compares the arriving colours at those indices, stopping at the
first mismatch. This avoids replaying every candidate. The search uses
no rotation at the splice. It considers only replacements fitting 21
before boundary cancellation and runs two more passes from improvements.
Further cancellations, equal-cost variants and omitted rotations could
supply other solutions. A miss gives no distance bound.

The indexed search on one Mac CPU worker took 1.13 s for setup and
34.73 s for the search, excluding input generation and verification.
Direct replay of the candidate segments took 524.24 s for search
excluding setup. The two result files matched byte for byte.
It checked 3,388,130,589 alternatives, found 853,861 matching bodies
and 571,878 changes of starting corner, including repeated assignments.
The first five anchors gave no new representative. Across the 79 sources
there were 11,478 requested representatives. The [23 hits](results/family-wave/rewrite.tsv)
span 14 anchors. One solution has length 19, four have length 20 and
18 have length 21. No hit came from simplifying the original solutions
alone. The columns are the canonical body, zero-based corner index and
solution in native digits.

The [verification script](family_wave_rewrite.py) expands those hits
under the source stabilizers to 236 different anchor rows. It checks
which of the transported rows were missing from *every* old route for
their destination. This removes 5,128 of 3,004,902 residuals across
305 of the 1,824 families. The script replays the 236 root solutions and
5,128 destination solutions in both the 60-site and 72-sticker models,
then generates a Lean kernel replay with budgets 21 and 23. The
[report](results/family-wave/rewrite.json) pins the sorted destination
solutions and generated source. It counts progress relative to this
particular plan. Other solution banks may cover the same rows. No
additional complete family or lower bound follows.

## Reproduction

Use the [family propagation setup](family_wave_reach.md#reproduction),
then from `lower/h200` run the following commands.

```sh
(cd ../../lean && lake env lean Fto/Lower/FamilyRewrite.lean)
python3 -B family_wave_rewrite.py --emit ../../data/FamilyReplacements.lean
python3 -B family_wave_rewrite.py --discover ../../data/new-orbit-feed
```

The first Python command checks the small saved inputs. The second
regenerates the pair census and replacement results from the original
feed. Adding `--direct` to discovery also runs a slower control that
applies the candidate moves explicitly and requires identical solutions.
The path supplied to `--emit` must be new.
