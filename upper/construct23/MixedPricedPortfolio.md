# Priced translated-family portfolio

`MixedPricedPortfolio.lean` adds the translated physical family to an
arbitrary existing `FixedBodyPortfolio.Panel`. The certificate price is
16 plus the actual suffix length. `known_at` proves the price is unique
within this catalogue. It is not a shortest-distance theorem.

| Budget | Suffixes | Fixed-frame states |
|---:|---:|---:|
| 16–18 | 1 | 11,520 |
| 19 | 3 | 34,560 |
| 20 | 13 | 149,760 |
| 21 | 41 | 472,320 |
| 22 | 73 | 840,960 |
| 23 | 81 | 933,120 |

The finite suffix counts are kernel checked by `eligible_counts`.
`point_injective` establishes the product count. `split_known` and
`extra_disjoint` separate the original selected-trit family from its
nonempty continuations. The latter add 921,600 fixed-frame states at
budget 23, before any overlap with other portfolios.

`known_iff` uses the physical edge recognizer and inverse continuation.
`exit_to_mixed` charges the panel exit before using the remaining
budget. `extended_criterion` reduces a complete named-slice claim to
the exact remaining holes in the enlarged panel. It supplies no
solutions for those holes. Physical alignment of the original panel
remains a premise. No global coverage follows. `not_full_slice` proves that this catalogue alone
cannot cover even the literal named slice in one frame. It compares the
933,120 catalogue indices with 239,500,800 distinct legal representatives
in that slice. It does not obstruct charged access or other portfolios.

## Check

Build `MixedSliceRecognition` and `SelectedTritPortfolio` and their
dependencies first. With their oleans and the project's
`lean/.lake/build/lib/lean` on `LEAN_PATH`, run

```sh
lean -j1 -o /tmp/MixedPricedPortfolio.olean upper/construct23/MixedPricedPortfolio.lean
```

The printed theorem axioms are propext, Classical.choice and Quot.sound.
