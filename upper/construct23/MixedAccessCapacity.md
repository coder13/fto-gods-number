# Charged access to the translated catalogue

For this catalogue, a route pays 16 + suffix length + access length.
Allow all sixteen moves, all 576 paired frames and every core index.
A fixed frame, access word and destination have at most one legal source.
The Lean theorem `source_unique` proves this using physical move and
symmetry injectivity on bounded legal states.

The raw word count through depth n obeys W(0)=1, W(n+1)=1+16 W(n).
Summing W(7 − suffix length) over the 81 continuations gives
286,522,849 slots. Multiplying by 576 frames and 11,520 cores gives
1,901,228,094,996,480 possible source slots, before deduplication.
The reference named-slice cardinal is
369,600 × 239,500,800 × 11,520 = 1,019,744,590,233,600,000.
The slot bound is approximately 0.18645% of that cardinal, even
allowing access in any frame. Multiple routes to the same source only
decrease the union. Thus this particular priced catalogue and short
access cannot by themselves cover a whole named slice.

Lean checks the physical uniqueness lemma, suffix-derived slot sum,
and integer inequality. The interpretation as a union cardinal also
uses the standard finite counting argument over words, frames and
cores and the named-slice cardinal; these are not combined into a
single kernel cardinality theorem here. This does not bound other
portfolios or arbitrary 23-turn solutions.

Build `MixedPricedPortfolio` and `SymmetryInverse` and their dependencies
first, with the project Lean library on `LEAN_PATH`, then run

```sh
lean -j1 -o /tmp/MixedAccessCapacity.olean upper/construct23/MixedAccessCapacity.lean
```

The printed axioms are propext, Classical.choice and Quot.sound.
