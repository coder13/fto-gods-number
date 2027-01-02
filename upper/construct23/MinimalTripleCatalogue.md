# Complete price-minimal short-triple catalogue

`MinimalTripleCatalogue.lean` provides a bounded executable catalogue
for each fixed middle word and outer board. It enumerates outer words
whose combined length is at most five. The test retains proper triples
with no cheaper outer pair inducing the same labelled 60-site action
for that middle. The catalogue retains all equal-price ties. The executable `pick` lookup
chooses the first matching action. `pick_complete` preserves the original
price bound and physical action, while `pick_congr` and
`pick_idempotent` verify deterministic deduplication at a fixed middle.

`minimalTest_iff` links the Boolean test to its physical specification.
`catalogue_complete` proves that every proper raw triple with middle
length ≤2 and outer sum ≤5 has a retained representative of no greater
price with exactly the same labelled action. Thus it works on every
colored start. `catalogue_fallback` proves that a legal state is within
23 exactly when it has a ≤11-run solution or a charged route through
this catalogue with unrestricted physical prefix and suffix.

The catalogue is an exhaustive specification. It is not the native
706,752-action catalogue, and no claim is made that it is small enough
for a full search. Native quotient enumeration, lexicographic tie
breaking, and physical overlap with existing inventories remain
separate obligations. No new solved-state count follows from this
recognition equivalence. In particular, the ≤11-run branch and the
actual target-owned prefix/suffix supply are still open.

Serial kernel check from repository root with prerequisites built

```sh
LEAN=lean
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
"$LEAN" -j1 -o /private/tmp/fto-check23/MinimalTripleCatalogue.olean \
  upper/construct23/MinimalTripleCatalogue.lean
```

The principal results use propext, Classical.choice and Quot.sound.
