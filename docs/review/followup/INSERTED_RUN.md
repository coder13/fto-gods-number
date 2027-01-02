# Variable anchors with arbitrary exits and one checkerboard action charged eleven

**Result.** In the regular native model, even with arbitrary priced anchors, arbitrary exits, both checkerboards, different choices for every individual corner, and all paired symmetries, this construction cannot cover a single whole named slice at either 21 or 23. This concerns the supply premise of `VariableCheckerAnchor.whole_slice_mixed` and its fixed-price specializations. The conditional Lean implication remains valid. This is a native counting argument, with no change to the global diameter bounds.

Write U h V from a solved frame. The anchor solution reversed is U, h is any of the 933,120 labelled elements on either board, and V is the exit. The construction charges 11 for h. Thus |U| + |V| ≤ k − 11, even if h happens to be cheap. The 576 post-transports permute the 12 solved frames, conjugate moves into moves and preserve or swap the boards as a pair. The code checks these properties. They introduce no new family of words when both boards and every solved frame have already been allowed.

| k | Outer budget | Maximum across the 24 selected assignments | Maximum across all 369,600 fixed-side assignments |
|---|---|---:|---:|
| 21 | 10 | 554,561,534,864,160 (0.05439% or less) | 3,073,888,030,757,004 (0.30144% or less) |
| 23 | 12 | 85,841,608,681,510,632 (8.418% or less) | 242,986,034,841,649,164 (23.829% or less) |

Each named slice has 1,019,744,590,233,600,000 states. We count tuples with multiplicity. Each tuple reaches one full state. Even the larger count which keeps all unreduced outer words reaches at most 622,091,352,087,416,988 tuples on any of the 24 selected assignments at 23. These ceilings require no statistical model of overlap.

## Counting proof

On the 369,600 balanced color assignments of S[0], let M count all 16 one-turn transitions with multiplicity. Let S sum over all actions of both checkerboards. For a palette orbit O on one board, a source in O maps to each target in O by exactly 933,120 / |O| elements. Thus S is a sum of blockwise sums weighted by that stabilizer. This includes nonfree palettes. We use the existing checkerboard group sizes from the full permutation BFS in `upper-here/selected.cpp`.

Normalize U and V separately to avoid consecutive turns of one face. Such a pair reduces to one turn or cancels. The proof leaves both seams unrestricted. Let W_n count normalized words of length n and let v count the projections of the 12 goals. For each n the vector

    f_n = sum over i=0..n of W_(n−i) S W_i v

counts all placements of the central action with n outer turns. Sum f_n through the outer budget. For the raw count take W_n = M^n. For the reduced count let W_0 = I, W_1 = M, W_2 = M² − M − 16I. For n ≥ 3, W_n = (M−I)W_(n−1) − 14 W_(n−2). An illegal same-face extension either combines to produce a unique shorter last turn, or cancels with 14 choices of predecessor avoiding the previous face, 16 for an empty prefix. The generating operator therefore satisfies

    [I − (M−I)t + 14 I t²] W(t) = (1+t−2t²) I.

Left multiplication gives the implemented recurrence on W(t) S W(t) v. No commutation with S is assumed. All coefficients are checked against the total number of words at each length, including the split, board and frame factors.

An independent transition recurrence keeps eight last-face arrays separately for each of the two outer-word stages. It extends each stage only on other faces and inserts S with no last exit face. All 369,600 cumulative entries agree at each depth through 12. Both computations share the projection, orbit enumeration and group-size premise.

## Reproduce from the review directory

```sh
c++ -std=c++17 -O3 followup/inserted_run.cpp -o /tmp/fto-review-insert
/tmp/fto-review-insert < upper-here/model.txt > /tmp/fto-review-insert.csv
cmp /tmp/fto-review-insert.csv followup/inserted_run.csv
```

The two checkerboards have 66 and 5,312 palette orbits in this projection. The maximum among the selected 24 at outer depths 10 and 12 is slice 7 in both counts. The raw and reduced tables include other depths to support comparisons. An upper count beyond the population is inconclusive.

**Implication for the search.** Any proof using this decomposition must allow some strictly cheaper h to fund longer outer words, or change the construction. At budget 21 even a fixed charge of 9 leaves only 12 outer moves and the same veto applies. With 13 outer moves the present reduced count is already inconclusive for some selected slices. The generic priced-anchor abstraction, families with actual element costs, multiple paid segments and unrestricted paths remain open.
