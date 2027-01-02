# Complementary entry and common-prefix transfer

A frozen pair of actual 13-turn entries has the form x, xh, with h in B.
The 10/10 bad-offset table excludes h, so the two 13-turn entries cover
all 933,120 targets of x B within 23 turns. This does not imply coverage
within 21 turns. The exact 9/9 translation has 49 misses.

The one-turn goal-end lifts and all 288 B-preserving paired actions yield
6,624 distinct fixed-frame B blocks. Of these, 864 are complete at 23;
576 are additional to the 288 images of the original pair. These counts
are disjoint by a full-site B-orbit key. They do not establish novelty
against other catalogues. The complete-at-23 blocks have 0, 49 or 44,091
holes at 21 under these particular routes. Testing all goal-end prefixes
through three turns on the three complete-at-23 orbits repairs none of
their 49/44,091/44,091 holes per representative. A separate ≤7-window
3+3 rewrite test also shortened none of the six words. Neither test
proves optimality.

## Common-prefix transfer

For the best pair, a one-turn lift and same-face reduction give two
12-turn words from the same goal frame. Both have a common five-turn
prefix, then seven-turn endings a and b. The full labelled action
Delta = a h b^-1 is a 3-cycle on center sites 39, 40, 53.

For any word q of length ≤5 from that frame, the resulting pair is
aligned exactly when the colors at those three sites agree after q:
if y = frame·q, this is y Delta = y, hence (y a) h = y b.
The entries each cost at most 12. Thus each block has full 23 coverage;
it has at most 49 holes at 21 using the 9/9 translated-ball test. No
assumption about labelled equality of the original colored paths is
needed. For q = uv, the test needs only the colors of the three sites
v maps into the cycle support after u. The code joins distinct colored
prefix states of depth ≤2 to distinct labelled suffix actions of depth
≤3, then normalizes the resulting full B orbits. All ≤5 prefixes admit
this split, so the projection join is exhaustive for this template.

The join has 225 colored prefixes, 2,913 labelled suffixes and 14,751
matching joins. It yields 10,913 distinct B blocks, including 3,281
complete at 21 and 7,632 with 49 holes. Exact union is 10,182,764,592
fixed-frame states at 21, with 373,968 holes in the selected blocks.
One block was already in the one-turn lift catalogue. Excluding that
block leaves 3,281 complete blocks and 10,181,831,521 covered states
at 21 in the new blocks. This comparison excludes only the named
one-turn catalogue, not historical work.

Intersection with the 24 exact named center slices is 506,849 states
at 21 and 506,880 at 23, with no side-0/side-1 overlap in this run.
Per-slice figures are in the JSON. These are fixed-frame states,
not symmetry-class counts or a whole-slice proof.

## Capacity and next decision

For this single template, even granting every ≤5 prefix a different
B block, there are at most 661,937 same-face-normalized words.
Allowing all 12 frames and all 576 paired symmetries, and granting
933,120 new states per image, gives at most 4,269,311,908,577,280
states. This is ≤0.418665% of one named slice of size
1,019,744,590,233,600,000, before imposing the triple condition or
subtracting overlaps. It cannot cover a whole named slice. Even the
optimistic bound requires at least 24 such templates to reach 10% of
one slice, and 120 to reach 50%. Actual requirements may be far larger.
This veto concerns this fixed ending/offset template and five-prefix
budget only. Broader endings, longer shared prefixes and different
interleavings remain open.

## Reproduction and proof scope

Run from lower/h200 in order
```sh
python3 global_checker_complementary_stripe.py > results/global-checker-complementary-stripe.json
python3 global_checker_complementary_orbit.py > results/global-checker-complementary-orbit.json
python3 global_checker_complementary_lifts.py > results/global-checker-complementary-lifts.json
python3 global_checker_complementary_two_prefix.py > results/global-checker-complementary-two-prefix.json
python3 global_checker_complementary_two_prefix.py --max-prefix 3 > results/global-checker-complementary-three-prefix.json
python3 global_checker_complementary_shorten.py > results/global-checker-complementary-shorten.json
python3 global_checker_complementary_slice.py > results/global-checker-complementary-slice.json
python3 global_checker_complementary_triple.py > results/global-checker-complementary-triple.json
```
The first step reads the frozen Pi source at the path in its script.
Input window hashes are recorded. The remaining scripts use the
recorded pinned pair and existing B-distance/offset tables. The last
run checks 32 direct factor projections and physically replays sample
solutions from complete and partial blocks in both models. The complete
counts use native permutation arithmetic and the exact B-distance
table. They have not been lifted to a Lean global coverage theorem.
Timings in each JSON are local CPU elapsed times, including that
script's setup; original source generation and prior distance-table
generation are excluded.

## Shorter common endings

A second bounded screen replaces the common five-turn tail d with d' and
the offset h with h' = d'^-1 d h d^-1 d'. This leaves Delta unchanged.
The 2+3 projection join checks full-site B membership of h' and retains
one shortest d' per offset. It finds 160 offsets, with retained tail
lengths 2/3/4/5 in counts 1/13/71/75. All 160 pass the 10/10 test;
none passes 9/9 without holes. The shortest tail is 11,13 (native
move indices), and its 9/9 test leaves 26 holes.

A reverse triple-position DP counts normalized prefix words, without
enumerating them. For each retained tail of length l, q with
|q|+2+l ≤ 12 produces two charged entries if the triple condition
holds. At cost ≤10 one entry suffices at 21. At cost 11 the 10/10
test suffices. At cost 12 the 9/9 test leaves holes. Counting all
such tuples, even those with holes or duplicate blocks, gives
86,902,426. Granting each tuple a new 933,120-state block, all 12
frames and all 576 symmetries gives at most
560,496,787,769,917,440 fixed-frame states. This is 54.9645% of one
named slice as a loose upper bound. The union of the 24 named slices
has at least 12 times the single-slice size, since each state can
match at most one named palette on each side. Thus this retained-tail
architecture can cover at most 4.581% of that union, even if every
tuple covers its whole block and there are no collisions. This veto
does not apply to unretained tails, other offsets or longer interleavings.

Reproduce the tail screen and count after the preceding commands
```sh
python3 global_checker_complementary_tail_variants.py > results/global-checker-complementary-tail-variants.json
python3 global_checker_complementary_tail_capacity.py > results/global-checker-complementary-tail-capacity.json
```
The DP and native offset membership tests are computational checks.
The tuple bound is not an observed union or a proof of coverage.

## Broader swapped-turn family

The broader predicate permits any noncommuting signed pair m,n and a
labelled tail t of length ≤2. Let a=m n t, b=n m t. The corner and edge
projections uniquely force h in the B group, if one exists, for
Delta=a h b^-1 to fix those projections. Retain the templates where
Delta is a center 3-cycle and h passes the 10/10 offset test. The
physical condition on a prefix q is that the three cycle sites have
equal colors in goal·q. Then (goal·q·a)h=goal·q·b. Both words cost
|q|+2+|t| before reductions.

The native screen finds 1,608 unordered labelled templates in 67
B-preserving symmetry orbits of size 24. A triple-position DP counts
107,692,019,832 nominally affordable word/template tuples with
|q|+2+|t| ≤12. Of these, 7,739,278,392 have a direct complete-block
guarantee at 21 from a single entry or the 10/10 test. These are
multiplicities, not distinct blocks. A length-12 pair may still cover
most of a block; its precise 9/9 holes are recorded per orbit.

Even granting every tuple an entire new block, both checkerboard sides
and 12 goal frames give at most 2,411,749,861,095,260,160 fixed-frame
states. The 288 side-preserving actions are already in the 1,608
templates. Under the native legal-product premise, the fixed-frame
population is 369,600 times the named-slice size, or
376,897,600,550,338,560,000,000. The upper is therefore 0.0006399%
of that population. This family alone cannot provide a large global
improvement. The bound does not include arbitrary longer tails, other
discrepancy supports or seam discounts. No full-slice coverage follows.

Reproduce with
```sh
python3 global_checker_complementary_swap_templates.py > results/global-checker-complementary-swap-templates.json
python3 global_checker_complementary_swap_orbits.py > results/global-checker-complementary-swap-orbits.json
python3 global_checker_complementary_swap_capacity.py > results/global-checker-complementary-swap-capacity.json
```
The screen and DP took approximately 1.0 and 4.2 local CPU seconds
respectively, including their own setup. This is a native upper bound,
not a new physically replayed union or a Lean global proof.
