# God's number for the Face-Turning Octahedron is at most 32

[coder13](https://github.com/coder13) · 30 December 2026 · [PDF](https://github.com/coder13/fto-gods-number/blob/main/upper/FTO-32.pdf) · [Repository](https://github.com/coder13/fto-gods-number)

Every legal position of the regular Face-Turning Octahedron (FTO) can be solved in **32 face turns or fewer**. Each of the eight faces can turn 120° in either direction for one move. Whole-puzzle rotations are free. Centres of the same colour are interchangeable.

This computer-assisted proof improves [Arhan Chaudhary’s upper bound of 33](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0). We use his 23-turn result for trapezoids. The new step is to choose the route into a trapezoid based on how cheaply we can finish from it.

Lean checks the deduction from four explicit inputs, the two-sided exceptional cases and the individual solutions in our catalogue. Section 7 explains which computations are external. The exact value of God’s number remains open.

## 1. Where can we save a move?

Suppose two different ten-turn sequences make trapezoids. From the first endpoint we know a 23-turn solution. From the second we know a 22-turn solution. Taking the second route saves the move we need.

Now exchange two centres on the opposite face class. The same two sequences still make the same trapezoids, but the better finish may have switched to the first route.

That observation drives the search. We can share a list of entrances among billions of positions while letting each position choose its own entrance. What matters is whether **the same position can miss on every route**.

There are three cases.

1. At least one face class reaches the target in at most nine turns. Apply the published finish and spend at most 9 + 23 = 32.
2. Both classes need more than nine turns, and at least one has an ordinary rank-ten entry. We check that each completion has a ten-turn entrance with a finish of at most 22 turns, or a direct solution.
3. Both classes are exceptional. Check the compatible pairs of exceptions and solve their remaining corner cases directly.

Most of the work is in the second case. A 22-turn finish for every trapezoid would be more than we need. For each ordinary start, just one entrance has to work.

## 2. Making trapezoids

Colour the eight faces of an octahedron like a checkerboard. In the notation used here, class A consists of U, F, BR and BL. Class B consists of R, L, B and D. Each edge has one sticker in each class. Either set can play the role of A.

On each A face the three centres and three edge stickers form a hexagon. A B turn cuts each of three adjacent hexagons into two trapezoids of three stickers each.

Chen Shuang’s method generates targets from solved. Allow every A turn. Allow a B turn only if each moving triple and each stationary triple on those hexagons is a solid colour. The two colours may differ. An entrance must match the A centres and edge identities of a target, up to rotation. The corners and B centres are free.

The [entrance proof](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/lean/Fto/Trapezoid.lean) shows that every target we use, including every restoration of edge identities, meets Chaudhary’s entrance condition. His 23-turn result therefore applies.

### How much of the puzzle do we keep?

There are 12! / (3!)⁴ = 369,600 ways to colour the A centres. Cyclically relabelling the three edges of any A colour preserves the colour seen on that side. We keep the cyclic order within each triple, so reversing a triple still matters. Edge parity is even. This leaves 12! / (2 × 3⁴) = 2,956,800 edge classes.

An A centre colouring and an edge class form a **projection**. Restoring the edge identities gives 3⁴ = 81 choices, called **lifts**. With a reference corner fixed to remove whole-puzzle rotations, each projection has 81 × 960 × 369,600 = **28,740,096,000 completions** from the lifts, corner states and B centre colourings.

Symmetry reduces the A centre colourings to 1,396 representative rows. Applying the same change of frame to the edges gives a table of 1,396 × 2,956,800 = 4,127,692,800 entries. Call one entry a **slot**. Different slots can stand for different numbers of projections.

### Distances (one face class)

The [backward search](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/run32/descent.log) starts at 27 target slots. The distance d₁ counts face turns to the target for one chosen class. The columns show counts before and after symmetry reduction. We call the stored distance the rank.

| d₁ | Projected states | Slots |
| ---: | ---: | ---: |
| 0 | 5,520 | 27 |
| 1 | 41,280 | 157 |
| 2 | 485,568 | 1,821 |
| 3 | 5,218,560 | 19,736 |
| 4 | 57,048,840 | 214,719 |
| 5 | 619,174,704 | 2,335,758 |
| 6 | 6,614,267,016 | 24,990,693 |
| 7 | 66,027,701,124 | 249,435,122 |
| 8 | 449,491,646,892 | 1,697,755,845 |
| 9 | 563,400,143,844 | 2,127,853,753 |
| 10 | 6,617,546,556 | 25,085,166 |
| 11 | 96 | 3 |
| **Total** | **1,092,833,280,000** | **4,127,692,800** |

For ranks one through nine we only need one move to a smaller rank. Repeating it reaches a target in at most nine turns. A [native scan](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/native.log) checked this property on all 4,102,607,604 slots in those layers. Even an overestimate of the distance would work if it had this downhill property.

This proves the first case using 9 + 23. The remaining starts have rank at least ten on both face classes.

## 3. Which trapezoids can we finish in 22?

We need a fast way to recognize a good finish. A useful trick is to take a position we already know how to solve and work out how many other positions can borrow its solution.

The four A faces generate a group H of 933,120 actions. Call a position with a known solution an **anchor**. If an anchor has a 14-turn solution, every position within eight A turns can reach it and finish within 22. A second anchor can cover a different part of the same orbit.

Write the positions in an orbit as *s h*, with *h* in H. If the anchor *s a* has a solution of length *m*, then it covers a shift *h* whenever the distance from *h* to *a* using A turns is at most 22 − *m*. The move sequence for the group element h⁻¹a takes *s h* to *s a*.

### How far does one anchor reach?

These counts follow from the [distance distribution in H](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/ha.log). They refer to actions in H, so the argument does not require different actions to give different positions.

| Anchor length | A turns available | Shifts covered | Shifts missed |
| ---: | ---: | ---: | ---: |
| 11 | 11 | 933,120 | 0 |
| 12 | 10 | 933,088 | 32 |
| 13 | 9 | 930,631 | 2,489 |
| 14 | 8 | 764,355 | 168,765 |
| 15 | 7 | 283,888 | 649,232 |
| 16 | 6 | 63,777 | 869,343 |

A 12-turn anchor leaves just 32 shifts to check. For several anchors, a shift escapes only if it lies in every missed set. Empty intersection proves coverage even when no anchor suffices by itself.

### From anchors to complete keys

A **key** has two parts. First normalize the ring pattern under A turns and symmetry. Then read the B centre colours relative to the corners in that frame. There are 27 ring types. The 27 phase-one target slots use a different equivalence, based on cyclic edge relabelling.

The [anchor replay](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/orbit.run) used the nine-turn return database with prefix depth 16. It checked 160,324,319 witnesses across 27 × 369,600 = 9,979,200 keys. Of these, **8,298,487 keys covered every shift**. We call these keys complete. A further 1,679,987 keys covered only some shifts, and 726 had no witness. With a complete key we can forget the shift. For an incomplete key we may still have a solution for the particular shift we need.

## 4. Looking for a position that misses every route

Fix one rank-ten slot and collect ten-turn routes to targets. For each route we want to know which completions might miss a complete key. Intersect those sets over the routes. An empty intersection means every completion has a good route.

### Forget the precise shape for a moment

Start with a restricted set of 11 terminal shapes. Form a set U of B colourings that can give an incomplete key for **some** permitted shape in **some** allowed symmetry. The [depth-16 database](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/run32/headers.log) puts 78,975 of the 369,600 colourings in U.

Outside U every shape in the family works. Inside U we may still succeed once we restore the precise shape.

The [route planner](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/UNIFORM.md) checks that the selected routes stay in the family for all 81 lifts and that the colour calculation below is the same for every lift. Cyclic relabelling of pieces commutes with performing a sequence of moves.

### Keep the same corners on every route

Let X denote the initial B colours and c the starting corner action. Write site permutations on the right, so (X p)[j] = X[p[j]]. Route i acts on the B sites by bᵢ and takes the corners to c pᵢ, including the final change of frame. Reading B colours relative to the corners cancels the route’s corner action.

> X bᵢ (c pᵢ)⁻¹ = X Dᵢ c⁻¹, where Dᵢ = bᵢ pᵢ⁻¹.

Choose route zero as a reference. Put y = X D₀ and hᵢ = D₀⁻¹ Dᵢ. Because D₀ permutes sites, y runs through every balanced colouring as X does. A failure requires y hᵢ c⁻¹ to lie in U for every route i.

For each colouring v, store a row V(v) with bit c set exactly when v c⁻¹ lies in U. For each y we take the bitwise intersection

> V(y) ∩ V(y h₁) ∩ V(y h₂) ∩ …

A bit survives only if the *same* corner state could fail on every route. For example, if two routes leave possible corner sets {2, 5} and {3, 7}, the slot is clear for that colouring even though neither route alone clears it.

The union U is invariant under the twelve rotations used to fix the reference corner, with the corresponding colour relabelling. This lets us use just 960 columns, or 30 words of 32 bits, per row. The CUDA search takes the intersections for all balanced colourings. If every intersection is empty, the slot is done. Restricting the list of routes can leave extra work, but it cannot create a false success.

### Put the missing information back

For each surviving pair that we refine, restore all twelve orientations. An individual shape can distinguish orientations that the union treated alike. In each orientation start with 81 live bits, one per lift. Follow the actual entrance words and clear a bit whenever a normalization of that lift gives a complete key. One lift might succeed on the first word and a second lift on the twentieth.

For slots still open, repeat the search with all 27 shapes. This enlarges U to 170,783 colourings, so each route is a weaker test. In return we get more routes, including routes for slots with no entrance in the restricted family. The [refinement procedure](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/UNIFORM_REFINE.md) keeps the finish budget at 22 throughout.

For individual checks we reconstruct the physical positions. A partial key suffices if it covers the specific shift. We replay the resulting solution move by move.

## 5. The count and a solution you can try

The [entrance replay](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/route-replay.log) counted 496,473,347 words. The [final reconciliation](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/reconcile-final.log) assigns each rank-ten slot to exactly one row below.

| First check that settled the slot | Slots |
|---|---:|
| Restricted shapes, empty intersection | 24,592,273 |
| Restricted shapes, exact lifts | 474,984 |
| All shapes, empty intersection | 13,958 |
| All shapes, exact lifts | 3,851 |
| Individual solutions for remaining lifts | 85 |
| Deferred for a check of both sides | 15 |
| **Total** | **25,085,166** |

### Solution lengths in the final catalogue

The 85 slots generated 112,691 occurrences. Removing 2,330 repeats left **110,361 distinct starts**. Lean checks one solution for each start. These are lengths of the words used in the proof. They do not tell us how many turns an optimal solution needs.

| Turns | Starts | Turns | Starts |
| ---: | ---: | ---: | ---: |
| 25 | 1 | 29 | 3,902 |
| 26 | 17 | 30 | 18,862 |
| 27 | 99 | 31 | 51,453 |
| 28 | 675 | 32 | 35,352 |

### A ten-turn entrance and a 22-turn finish

Here is the [first catalogue entry](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/points.tsv), in physical face notation. The sticker string uses nine digits per face in the order U, R, L, F, B, BR, BL, D.

```text
000000355111122111222211222333333066444477444555555600666666533777744777
```

A prime indicates a counterclockwise turn viewed face-on. To try the example, start solved, read the sequence backwards and invert each turn. Now solve forwards. At the line break, the class A trapezoids are in place.

```text
B BR' B U B' L R' B' L R'
BL' F' BL' F BL' U F' R F' BR' F' D R B BR BL F' BR' F BL' B' R'
```

## 6. Closing the last 15 slots

Take any scramble still unaccounted for. If either side had rank at most nine, section 2 would solve it. If either side were among the 25,085,151 ordinary rank-ten slots, sections 3 to 5 would solve it. The [row audit](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/deep765.log) matched all 1,396 rows and found precisely the 15 deferred slots left at rank ten.

Thus **each side** must belong to the same list of 18 representatives, comprising those 15 and the three rank-eleven slots. This is a much stronger restriction than having one exceptional side.

Both views describe the same twelve edges. Take a representative on the first side, restore an edge lift, then express those very edges in the other checkerboard frame. Only second-side representatives compatible with that edge arrangement can occur. Joining the two views fixes both centre colourings and the edges, leaving the corners to solve.

The [finite join](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/lean/Fto/JoinProofRare.lean) checks all 18 first-side rows against the compatible second-side data. Every match reduces to one of [157 base tables](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/lean/Fto/FamilyCover.lean) whose solutions cover every legal corner completion within 32 turns. Even when both ranks are eleven, this avoids requiring a 21-turn finish from an arbitrary trapezoid.

As a separate check, the [overlap calculation](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/checkpoint765.log) counts starts with both ranks at least ten, with a reference corner fixed. A start covered from both sides counts only once.

| Check | Starts |
|---|---:|
| Both classes at rank ten or higher | 1,155,720,372,584,474,880 |
| Covered from at least one ordinary slot | 1,155,720,372,583,023,360 |
| Remaining for the exceptional check | 1,451,520 |
| **Uncovered after both checks** | **0** |

This exhausts the possibilities and gives the upper bound of **32**.

### What we checked a second way

The [sticker checker](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/stickers32.py) builds turns geometrically on the 72 stickers of an octahedron. It uses no solver move tables. It recovered 37,260 trapezoid configurations, or 447,120 including the twelve class-preserving rotations. The [replay](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/stickers32.log) checked all 27 example words and verified the ten-turn entrance and solved endpoint of every catalogue entry.

The [raw-file audit](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/verify_archives32.py) read the packed ranks directly, compared all 863 plan sequences with the listed slots and reconstructed the residual starts with multiplicity. [All 5,663 file digests matched](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/verify-archives32.log) between the retained local files and the H200 record. Both runs used shared code, so a common software error could survive this comparison.

## 7. What has to be trusted?

The [final Lean theorem](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/lean/Fto/Run32.lean), `Fto.Physical.Run32.upper32`, makes four assumptions explicit.

| Hypothesis | Evidence supplied outside Lean |
|---|---|
| `Downhill` | The CUDA rank table, CPU descent scan and [comparison of move and frame actions](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/actions.log) agree with the physical coordinates. |
| `PhaseTwo` | Chaudhary’s published computation supplies the 23-turn bound on the trapezoid domain. The radius-one search and its exceptional solutions were not independently rerun here. |
| `CompleteKeys` | The native anchor replay and orbit checks establish a 22-turn finish for every shift of every marked key. |
| `Partition` | Rust planning, CUDA intersections, CPU [lift checks](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/lift.log) and [group rechecks](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/checkpoint765.recheck) account for each ordinary completion by a complete key or a catalogue entry. This includes the correspondence between the native and formal coordinates. |

Lean checks the target inclusion, the exceptional join, the direct solutions, the individual catalogue words and the deduction from these assumptions. The [build record](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/results/run32/finallean.run) confirms the conditional theorem compiled. A successful build alone cannot establish the four hypotheses.

Seven of 22,336 centre transitions selected different symmetry witnesses in the two implementations. They agree on the destination centres, but the corresponding edge indices need not be identical. The [CPU descent checker](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/native_descent.cpp) uses the witnesses from Lean’s tables directly. The CPU scans on Linux and macOS both found zero missing descents.

The [scalar cross-check](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/run32/sample-replay.log) sampled 3,124 primary slots across the 766 blocks. A [second CUDA pass](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/results/run32/secondary.log) checked all 17,909 slots sent to the unrestricted family of shapes. We have not recomputed every primary intersection with a different implementation. That is the main remaining verification risk in the new search.

### Checking the compact evidence

Use [the verification revision](https://github.com/coder13/fto-gods-number/tree/d0fdcebebfb341067b1213118adb022de6afd9a7) with Python 3.10 or newer, assertions enabled, and Lean 4.37.1. Run these commands in a fresh clone of the repository.

```sh
git checkout --detach d0fdcebebfb341067b1213118adb022de6afd9a7
shasum -a 256 -c upper/results/run32/SHA256SUMS
python3 -B upper/reconcile32.py
python3 -B upper/stickers32.py
(cd lean && lake build Fto.Run32)
```

On Linux, `sha256sum -c` also works. After checking the file digests, the reconciliation should report 112,691 occurrences and 110,361 matches to the Lean data. The sticker replay checks the words geometrically. The final command builds the formal argument.

These checks need no GPU. Rebuilding the native tables and counts is a separate task. The [reproduction guide](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/REPRODUCE.md) describes the Rust, C++ and CUDA stages and the full rank-ten run. The large raw archives are outside Git. We ran the stages individually. The combined launcher still needs testing on a second clean machine.

## 8. Distances in the radius-one search

The following data come from [Chaudhary’s radius-one search, section 5](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0). We include them to show exactly where the 23-turn input enters the proof. We did not regenerate this table.

Depth counts turns from solved while staying within one turn of the trapezoid set. The two middle columns split each layer into trapezoid positions and positions one turn outside that set. The last column counts symmetry classes of the entire layer.

| Depth | All positions | Trapezoids | One turn outside | Symmetry classes |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 16 | 16 | 0 | 2 |
| 2 | 208 | 160 | 48 | 10 |
| 3 | 2,112 | 1,344 | 768 | 88 |
| 4 | 18,144 | 10,464 | 7,680 | 756 |
| 5 | 142,568 | 78,248 | 64,320 | 5,941 |
| 6 | 1,063,524 | 561,828 | 501,696 | 44,323 |
| 7 | 7,564,483 | 3,832,139 | 3,732,344 | 315,209 |
| 8 | 50,842,379 | 24,425,467 | 26,416,912 | 2,118,499 |
| 9 | 321,146,096 | 145,767,040 | 175,379,056 | 13,381,199 |
| 10 | 1,908,264,907 | 838,830,995 | 1,069,433,912 | 79,511,239 |
| 11 | 10,774,225,218 | 4,629,267,282 | 6,144,957,936 | 448,926,538 |
| 12 | 56,886,825,020 | 23,117,016,156 | 33,769,808,864 | 2,370,286,299 |
| 13 | 272,907,692,242 | 103,404,726,378 | 169,502,965,864 | 11,371,160,840 |
| 14 | 1,205,400,844,025 | 437,976,942,489 | 767,423,901,536 | 50,225,054,574 |
| 15 | 4,927,829,457,722 | 1,638,004,152,562 | 3,289,825,305,160 | 205,326,270,927 |
| 16 | 17,470,630,274,961 | 5,083,007,870,465 | 12,387,622,404,496 | 727,943,014,407 |
| 17 | 51,938,089,654,096 | 13,431,645,508,880 | 38,506,444,145,216 | 2,164,087,230,780 |
| 18 | 129,093,777,358,795 | 27,403,264,721,395 | 101,690,512,637,400 | 5,378,907,682,011 |
| 19 | 248,172,642,447,065 | 41,003,239,689,673 | 207,169,402,757,392 | 10,340,527,223,988 |
| 20 | 348,383,381,468,811 | 40,267,258,644,491 | 308,116,122,824,320 | 14,515,974,793,792 |
| 21 | 322,308,310,871,143 | 23,052,443,371,951 | 299,255,867,499,192 | 13,429,513,499,121 |
| 22 | 175,317,878,249,563 | 5,888,866,994,371 | 169,429,011,255,192 | 7,304,911,945,477 |
| 23 | 43,543,324,356,489 | 307,366,026,849 | 43,235,958,329,640 | 1,814,305,343,437 |
| 24 | 2,331,642,177,161 | 91,479,353 | 2,331,550,697,808 | 97,151,763,529 |
| 25 | 727,853,227 | 3 | 727,853,224 | 30,327,228 |
| 26 | 24 | 0 | 24 | 1 |
| **Total** | **1,345,036,492,800,000** | **158,645,329,920,000** | **1,186,391,162,880,000** | **56,043,189,900,216** |

Only the trapezoid column matters for the 23-turn input. At depths 24 and 25 it contains 91,479,353 + 3 = **91,479,356 positions**. Chaudhary supplied shorter solutions for them with unrestricted moves. All 24 positions at depth 26 lie outside the trapezoid set.

## 9. How the bound came down

**36 → 35 → 34 → 33 → 32**

The first row records [antipodeaddict’s 36-turn proof](https://github.com/antipodeaddict/ftoupper). The next four rows follow [Chaudhary’s account of the improvements through 33](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0). The last row is the present result. The budgets describe the main cases. Each argument also handles its exceptions.

| Bound | Entrance | Finish | What changed |
|---:|---:|---:|---|
| 36 | Varies | Varies | The original proof combined a stricter entrance with a radius-four search and a joint check of the hardest cases. |
| 36 | 11 | 25 | Chen Shuang’s relaxed trapezoid target gave another route to 36. Staying inside the target set sufficed for a 25-turn finish. |
| 35 | 10 | 25 | Choosing the better face class left 138,240 starts at distance 11 on both sides. Direct solutions took at most 26 moves. |
| 34 | 10 | 24 | All 1,180,056 positions in the last radius-zero layer had solutions of at most 24 moves when allowed to leave that set. |
| 33 | 10 | 23 | The radius-one search and shorter solutions for the remaining 91,479,356 trapezoid positions gave a 23-turn finish. |
| **32** | **9 or 10** | **23 or 22** | **Use 9 + 23 when possible. Otherwise choose a ten-turn route with a 22-turn finish, or solve the remaining cases directly.** |

### Why the last move is different

A bound on each phase separately charges both worst cases to the same scramble. Here we ask whether a start that needs ten turns to enter has to pay 23 more on every route. The intersection test, the direct solutions and the two-sided check together rule that out.

A 32-turn solution gives an upper bound for its start. Proving a matching lower bound would require ruling out every shorter solution for some legal position. That question remains open.

### Credits and evidence

This work builds on Chen Shuang’s trapezoid method and Arhan Chaudhary’s [Omelettehedron solver](https://github.com/ArhanChaudhary/omelettehedron/tree/199a29026d4630cc1fa867d7e6246ef08ff68825) and published 23-turn finish. The [proof summary](https://github.com/coder13/fto-gods-number/blob/10ebc386eef784762dcb58da03ebb5e3ca26e90d/upper/STATUS.md) links the case split, computation records and Lean sources. The [verification instructions](https://github.com/coder13/fto-gods-number/blob/d0fdcebebfb341067b1213118adb022de6afd9a7/upper/REPRODUCE.md) include the additional sticker and file checks.
