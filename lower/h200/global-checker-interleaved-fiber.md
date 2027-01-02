# Two paid interruptions and a full-state witness

Fix a checked full-state witness from `x` to a solved frame of length
`c`. Let `H_A, H_B` be the checkerboard groups of labelled site
actions, with internal distances `d_A, d_B`. For a two-turn word
`u = b a`, with `b` a B turn and `a` an A turn, the following is
sufficient for a full state `y`:

* `y = x h u k` on all 60 sites, for `h` in `H_A` and `k` in `H_B`;
* `c + 2 + d_A(h) + d_B(k) <= 21`.

The certificate is the inverse of the two internal paths and the middle,
followed by the witness for (x). This charges the complete route. A
projected match alone is never accepted as a solution.

## When the count is exact

Write (H_A=C_A T_A), (H_B=C_B T_B) for the independent core and
trit factors in the native checkerboard model. The core has 11,520
actions and the trit factor 81. The core fixes edges and the trits fix
corners. On the chosen palette (S_0), (T_A,C_B) act trivially,
(C_A) has 11,520 distinct images of (x_{S_0}), and (T_B) has 81
distinct site actions. The script checks these facts for the selected
anchor. The corner projections of both cores coincide, contain every
move, and act freely on (x)'s corner row. Its edge labels are distinct.

For each retained middle (u), the edge intersection
(T_A\cap u T_B u^{-1}) is trivial. Thus the edge output determines the
two trit factors uniquely. Distinct retained middles have disjoint edge
double cosets (T_A u T_B). Given those trits and (u), the output
on (S_0) determines (C_A) uniquely. The corner output then determines
(C_B) uniquely. Consequently all the charged products counted here
give different full visible states, including when their centers repeat.
The 49 retained middles are one actual word per edge double coset.
The other 15 words are omitted, since equal edge cosets alone do not
prove equal full-state coverage.

For a named (S_0) palette (z), project the two groups to (S_0)
and histogram their full actions by internal cost. For each retained
middle and each projected (T_B) action, undo the latter and (u)
on (z). Look up that palette in the 11,520 images of (x_{S_0})
under (C_A). Multiply the corresponding cost histograms, keeping
only (d_A+d_B\le 21-c-2). The injectivity argument makes the sum
an exact count of full states in this particular family and slice.
Subtract it from the legal slice size to get the exact complement for
this family. The product census and the physical group decomposition
remain native computational premises.

## Frozen control

The anchor is slice 7's state in the JSON output, with solving scramble
`6ac` of length 3. The middle candidates are all 64 signed `b a`
words, and the selected 49 disjoint edge double cosets retain one word
each. The remaining internal budget is 16. The full family, before
restricting to a selected slice, contains exactly 33,269,052,465,355
distinct named full states. Its intersection with the 24 distinct
selected (S_0) slices totals 2,508,296,457. Of these, 99 occur in
the frozen 24,463-state witness bank. The remaining 2,508,296,358
are new only relative to that bank. The JSON contains a dual-model
replayed example per slice, exact cost histograms, and complements.
It does not reconcile the wider historical inventory.

Even allowing all 576 paired symmetry images, at most
19,162,974,220,044,480 states of any one named slice can come from
this anchor family, at most 1.8792% of its
1,019,744,590,233,600,000 states. This deliberately loose bound counts
every state in every image as if it lay in the slice. It rules out
this one anchor family as a whole-slice certificate.

## Capacity of short-prefix variants

The separate capacity calculation permits *every* arbitrary prefix of
length at most (k), both checkerboard orders, all 12 starting frames,
and a middle of at most two arbitrary turns. A middle with an initial
(A) turn or terminal (B) turn can absorb it into the respective
adjacent factor without increasing cost. The remaining forms are empty
or one of 64 `b a` words. Let (n_j) count locally normalized prefix
spellings of length (j), and (P_d=\sum_{r+s\le d}H[r]H[s]) for
the internal distance histogram (H), with (P_d=0) for negative
(d). An upper bound on the number of full states at budget (D) is

`24 * sum(j=0..k) n[j] * (P[D-j] + 64*P[D-j-2])`.

This counts tuples, including collisions, so it is a veto only when
below the desired population. At (D=21), prefix depth 9 caps
coverage at 5.7133% of the fixed-frame population; depth 11 caps it
at 42.4142%. Depth 12 makes the bound inconclusive for full coverage.
At (D=23), the corresponding first inconclusive depths for 10%,
50%, and 100% are 8, 9, and 10. This does not show that those depths
achieve the thresholds.

The same absorption argument gives a bound for alternating sequences
of up to r checkerboard factors, separated by at most two arbitrary
turns per seam. Each seam normalizes to empty or one of 64 charged
opposite-order two-turn words. Padding with identity factors gives
the tuple bound 24 times the cumulative coefficients through D of
H(z)^r (1+64z^2)^(r-1), where H(z) is the internal distance histogram.
At budget 21 the four-factor bound is 2.2213% of the population.
Five factors give 62.3284%, and six make this bound inconclusive.
At budget 23 the corresponding four- and five-factor bounds are
0.5830% and 23.4348%; six are inconclusive. These are upper bounds
on this restricted route language, not constructions reaching those
fractions. The rotation actions preserve or exchange the two sides,
so the two-order family is also closed under the free rotations.

## Obstruction for the selected union

The 24 selected named slices have 6,912 distinct side colorings on
each side after the 576 paired actions. Their saturated union contains
5,061,574,656 named center pairs, or 13,965,133,586,362,269,696,000
fixed-frame full states under the legal-product premise. The capacity
script checks that every paired action conjugates the checkerboards
into themselves or exchanges them, and permutes the solved frames.

At budget 21, four alternating checkerboard factors with at most
two paid turns per seam, and no arbitrary prefix, have at most
8,372,104,586,065,214,686,440 full-state outputs. This is less than
the saturated selected union by at least
5,593,029,000,297,055,009,560 states. The whole selected union therefore
cannot be covered by this architecture. Since the architecture is
invariant under the paired group, its holes in the saturated union
are contained in the union of the images of the original holes.
The original 24 slices together have at least
9,710,119,792,182,387,170 holes, over 39.67% of their combined
population. This is an average bound, with no assertion about a
particular slice. Allowing one arbitrary prefix turn makes the
four-factor bound inconclusive. Five factors without that prefix
also escape this particular veto.

Reproduce from `lower/h200` with

```sh
python3 -B global_checker_interleaved_fiber.py
python3 -B global_checker_interleaved_capacity.py
```

The first takes about 9 seconds locally including 343 dual-model
control replays and example certificates. Neither result is a Lean
proof of the native group inventory or a global diameter certificate.
