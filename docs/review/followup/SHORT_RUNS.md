# A large part of any solution catalogue must switch checkerboards often

## New counting result

Consider solutions that include a single contiguous run of at least 10 turns on one checkerboard within 23 turns, or at least 8 within 21. Each leaves at most 13 turns outside that run. Even if we grant **every** checkerboard action for the middle, the fraction covered is bounded above by 9.3863% globally, 9.9345% on each of the 24 selected named slices and 11.4777% on any named assignment. This restriction concerns the existence of even one such word per state. It allows different prices, frames, opening lengths, exits and boards for every target.

Combined with [the earlier few-run bound](../global-here/README.md) and [the per-slice bound](../upper-here/README.md), this has concrete consequences.

* At least 70.518% of all positions lie outside the union of ≤5 runs at 23 and any run of length ≥10 at 23. For each of those positions any solution within 23 must have at least six runs, each of length at most nine.
* At least 17.8259% globally, and at least 14.3441% on **every** selected slice, lie outside the union of ≤8 runs at 21 and any run of length ≥8 at 21. A full-slice 21 certificate must supply at least 146,274,010,543,962,596 rows per slice using at least nine runs, all no longer than seven.
* The older uniform-charge 11 criterion also has a sharper upper bound. At 23, at most 0.7413% of any selected slice has such a representation. At 21, at most 0.004313%. At outer budget 14 the unpriced count becomes inconclusive.

These are union bounds with no independence assumption. An unsolved position may have many solutions in the allowed form, or none within budget. No unrestricted exclusion or new diameter bound follows.

## Argument

Write the path from solved as U h V. Fix the board of h. Grant any of the 933,120 labelled actions h on that board, with no price, and minimize |U| + |V| for the endpoint. Group the eight faces into four axes of opposite, commuting faces. Each axis has one face from each board. In an outer word, consecutive turns on an axis reduce to one of four singles or four opposite-face doubles, or disappear. This uses order three and commutation. After repeating the reduction, consecutive nonempty groups have different axes.

In a minimal representation the group next to h on each nonempty side must be a **single turn on the other board**. If it contained a move on the board of h, commute that move next to h and absorb it. This would shorten the outer words. The price of the changed h is immaterial because the larger counting family grants all of them. One cannot assume this absorption preserves an element-specific price.

The number of unrestricted outer spellings by turn cost begins R₀ = 1, R₁ = 16, R₂ = 208. For n ≥ 3, Rₙ = 12(Rₙ₋₁ + Rₙ₋₂). With a specified central board the adjacent condition gives L₀ = 1, L₁ = 8, and Lₙ = 6 Rₙ₋₁ for n ≥ 2. Modulo 12 free rotations, the count through outer cost 13 is bounded by

    2 × 933120 × Σ(i+j≤13) Lᵢ Lⱼ = 2,948,058,779,461,833,300,480.

All 12 goals are included when counting fixed-frame states. The 576 paired symmetries preserve the alphabet and preserve or exchange the two checkerboards. They contribute no additional factor.

For a selected slice the program performs the same count on the 369,600 balanced assignments, tracking the last axis of the outer word. Each possible h is counted by summing over the input palette orbit and multiplying by 933,120 divided by its size. The first turn of V is constrained just as the last one of U is. After that step only the last axis matters. The cumulative maximum for the 24 slices at outer cost 13 is 101,305,856,649,389,436 at slice 7. Each slice has 1,019,744,590,233,600,000 full states.

## Checks and reproducibility

The C++ program checks the 60-site identities, all 576 transports and total word counts through outer cost 15. The independent Python check enumerates words in each direction, with commuting turns sorted lexicographically. It joins the projected orbits from the two ends, and checks all 24 targets through outer cost 4. It also recomputes the union arithmetic. Counts use the project's native model, group sizes and legal inventory. This is a computational bound, with no Lean theorem asserted.

Run the checks from the review workspace.

```sh
c++ -std=c++17 -O3 followup/inserted_axes.cpp -o /tmp/fto-review-axes
/tmp/fto-review-axes < upper-here/model.txt > /tmp/fto-review-axes.csv
cmp /tmp/fto-review-axes.csv followup/inserted_axes.csv
python3 -B followup/axes_audit.py
```

[Per-slice counts](inserted_axes.csv) · [Verification](axes_audit.log)
