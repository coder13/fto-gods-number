# Selected trit in named-slice coordinates

`SelectedTritPortfolio.lean` links the existing `SelectedTritLink` family
to `NamedSlicePortfolio`. The literal slice uses the twelve physical sites
and colors in `WeakSliceFiber`. It is not assumed to be the same as a
different named palette in the guard catalogue.

* `index_spec` supplies full physical equality between the decoded
  canonical coordinates and the existing B-trit endpoints.
* `index_injective` uses the prior physical uniqueness proof, so
  `indexed_bound` covers 11,520 distinct framed states in the literal slice.
  Each has a bound of 16 turns, charged as 4 entrance + 11 B + 1 exit.
* `basePoint_injective` constructs 88,519,495,680,000 distinct legal
  states in the same literal slice by varying the opposite palette and
  edge at one corner index. It supplies no move bounds for those states.
* `not_full_slice` proves that the selected-trit family cannot cover the
  whole named slice. Already 369,600 distinct legal palette points exceed
  the 11,520 selected-trit endpoints. This is an obstruction to using
  that one family alone, not a distance lower bound.
* `extend` adds this image to any physically sound charged portfolio.
  An exit into it costs its actual length plus 16. The existing portfolio
  and its exits remain valid, and the enlarged destination masks can be
  used by the same exits. `extended_criterion` gives the exact remaining
  full-slice obligation after the union.
* `residual_at_21` reduces the whole-slice obligation to every legal
  state outside that image. The complement has no solving certificate
  supplied here. The result does not assert novelty against other banks,
  a whole-slice bound, or a global 23-turn bound.

The selection of coordinates is noncomputable. It is a proof of
representation, not an efficient lookup or a new native enumeration.

## Check

After building the dependencies listed in `NamedSlicePortfolio.md` and
`SelectedTritLink`, set `LEAN_PATH` to their isolated compiled directory
and `lean/.lake/build/lib/lean`. Run

```sh
lean -j1 -o /tmp/NamedSlicePortfolio.olean upper/construct23/NamedSlicePortfolio.lean
lean -j1 -o /tmp/SelectedTritPortfolio.olean upper/construct23/SelectedTritPortfolio.lean
```

Place the output directory on `LEAN_PATH` for the second command.
The printed axioms are propext, Classical.choice and Quot.sound.
