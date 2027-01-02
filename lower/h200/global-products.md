# Which 23-turn constructions can cover the FTO?

This is a feasibility test. It credits zero new solutions. A position outside
one construction may have an easy solution by another route.

## The family budget

The symmetry census counts 56,800,010,473,823,856 families. The two lists
`global-return-completed.tsv` and `family-wave/seams-additional.txt` have
3,213 distinct canonical keys together. Their complement has
56,800,010,473,820,643 families. This snapshot does not add individual row
counts across partially covered families.

For 720 hours, take the **whole** census divided by the number of proof
objects that can be processed, including setup, exceptions and checking.
The rates are hypothetical. Values are rounded up. A family equivalent
is a whole canonical family of work, with overlap removed.

| Objects per second | Family equivalents per object | State symmetry classes per object |
|---:|---:|---:|
| 1 | 21,913,584,288 | 252,444,487,703,199 |
| 1,000 | 21,913,585 | 252,444,487,704 |
| 1,000,000 | 21,914 | 252,444,488 |
| 1,000,000,000 | 22 | 252,445 |

This is a throughput requirement. It supplies no measured A40 runtime.
A method that combines a general theorem and a sparse list of exceptions
only has to pay the per-case cost on its actual exceptions.

## Model and results

Choose a checkerboard independently for each end of a solution. Each end
allows any number of turns on its chosen faces and at most k triples
`b a b⁻¹`, with a on its chosen side and b a noncommuting turn on the
other side. A triple costs three. Between the ends allow any sequence of
at most m turns. Charge the full concatenation at most 23 turns before
any cancellations across pieces. Seven triples per end already allow
all repetitions that can fit. This language is closed under reversal
with inversion and changes of frame. Starting from solved, a fixed
sequence gives only one position up to whole-puzzle rotations.

The native upper counts include duplication across products. Thus they
can exclude a method even if they cannot prove a single position solved.

| k | m tested | Maximum coverage, rounded up | Minimum families needing another route | First m passing this count |
|---:|---:|---:|---:|---:|
| 0 | 11 | 91.76% | 4,681,970,370,667,683 | 12 |
| 1 | 7 | 73.68% | 14,954,257,162,689,474 | 8 |
| 2 | 6 | 96.26% | 2,129,847,193,617,185 | 7 |
| 3 | 5 | 68.12% | 18,112,404,069,393,445 | 6 |
| 7 | 5 | 71.75% | 16,049,061,333,243,032 | 6 |

A canonical body covers at most 48 × 11,520 positions, giving the
family floor by division. A method may use a longer middle, a different
end language, or another route for exceptions. The first passing m only
means the size obstruction disappears. No coverage follows from it.

## Counting without expanding all families

Write H for one checkerboard subgroup. Its exact distance histogram acts
on all 60 labelled slots. Within each end replace every run of H moves
by a cheapest run for the same permutation. If H(z) is its histogram,
the coefficients of

    H(z) Σ (48 z³ H(z))ʲ,   0 ≤ j ≤ k

bound the number of end descriptions by cost. These descriptions keep
the exact number of triples. The one-sided power for j = k counts
descriptions whose allowance is exhausted.

Choose a shortest possible middle for the given end types. Combine
turns about the same face and commute opposite faces into axis blocks.
A first or last double block would have one face on each side and one
could be absorbed by the adjacent end. Thus both outer blocks are
singletons and determine the two checkerboards. For the empty middle,
keep four choices. There are 16, 192 and 2,304 choices at lengths
1, 2 and 3. After that the count is 12 times the sum of the previous
two counts. Each interior block has three axis choices and four
settings at either cost 1 or 2.

A boundary of three singleton blocks of the form `b a b⁻¹` forces the
adjacent end to have spent all k triples. Otherwise the triple can move
into that end at equal total cost, shortening the middle. Among n-turn
middles, 6 M(n−2) have such a left boundary for n ≥ 3, by collapsing
the triple to its last turn for counting. The right count is identical.
There are 96 with both boundaries at lengths 3 and 4, then 36 M(n−4)
for n ≥ 5, including the single shared turn at n = 5. Direct enumeration
checks the counts through 6. For each middle multiply the appropriate
two end polynomials, then sum costs through 23−n.

For k = 2 and m = 6, the uncorrected count is 103.49% of the puzzle.
Boundary absorption alone lowers the count to 31,074,914,272,930,301,027,808
descriptions, below 99% of 31,408,133,379,194,880,000,000 positions.

## Removing repeated actions inside an end

For one triple g, consider the set H g H. The independent factors of H
have sizes 81 and 11,520. On the first, minimize over both sides. On the
second, for each left factor there is exactly one right factor restoring
the corners to identity. Minimize the other centres after that restoration.
The combined key identifies the whole set because the factors have
disjoint supports preserved by g.

The 48 triples yield 24 sets with two triples each. For a fixed key z
each triple has 9 × 2 = 18 pairs (l,r) with l g r = z. For any x,y in H,
the cheapest cost of x z y through either triple is

    3 + min (d_H(x l) + d_H(r y))

over the 36 pairs. Indeed every expression a g b = x z y gives the
pair (x⁻¹ a, b y⁻¹) and every pair works. For the first triple retain
only x for which the first left factor x l is least among its 18
alternatives. This selects one x per orbit, since the 18 possibilities
give exactly the decompositions of the same action through that triple.
That leaves 51,840 × 933,120 = 48,372,940,800 distinct actions in a
single set. Symmetry and inversion map the triples transitively across
both sides, so one minimum-cost histogram suffices. The direct check
deduplicates every labelled action separately through cost 7 on both sides.

Use this histogram for disjoint H g H segments, leaving a single triple
between segments and a final g H when needed. Remaining duplicates make
the result an upper count. The detailed ceiling for k = 2 and m = 6
falls to 30,230,413,075,012,321,510,752.

The optional minimum core count takes the largest capacities first,
then allows up to 96 images per normalized, side-assigned core. It
counts normalized descriptions used by this counting argument. A
single program can generate many such descriptions.

## Control and reproduction

The control replays `results/global-splice-answers.tsv` in both models.
For the 2,712 supplied length-23 solutions, only 10 split literally with
k = 2 and m ≤ 6, and 12 with k = 7 and m ≤ 6. This selected sample tests
reuse of those exact solutions. There is no search for alternatives in
that test and no inference about optimal distance.

Run from the repository root with the project's Lean dependencies built.

```sh
python3 -B lower/h200/global_products.py > /tmp/fto-products.json
cmp /tmp/fto-products.json lower/h200/results/global-products.json
cd lean
lake env lean Fto/Lower/GlobalProducts.lean
```

Lean checks the two absorption lemmas, the action identity behind the
minimum, the simpler generating-function arithmetic and the conditional
fallback and month inequalities. The subgroup histogram, puzzle size,
normal-form counts and native minimum histogram remain external inputs.
This is research toward a global search, with no change to either bound.
