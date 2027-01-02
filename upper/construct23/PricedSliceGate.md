# Exact priced named-slice gate

`PricedSliceGate.exact_at` preserves the total displayed charge at every budget
up to 23. Split the original word into proper board runs. A route with at most
11 runs stays in the short branch. Otherwise the forced-triple lemma supplies
a middle of length at most two and outer lengths summing to at most five.
Replace only those outer words by a catalogue representative with the same
60-site labelled action and no larger charge. The access and exit words are
unchanged. This proves both directions of the recognition criterion.

`finiteGate_iff` applies the criterion to the canonical legal joins of all
24 named slices. It requires a legal representative of each named palette.
The coordinates range over 369,600 opposite palettes, 239,500,800 edge rows,
and 11,520 corner indices per slice. Canonical coverage and legality come
from `NamedSlicePortfolio`. A failing exhaustive gate excludes a 21-turn
solution at that join in the stated physical model. A failed search in a
narrower native catalogue does not do so.

`upper_of_gate` gives the global 23-turn implication from the complete
21-turn gate and the separate at-most-two-turn entrance premise. Neither
supply nor entrance is established here. The catalogue is the exhaustive
labelled-action specification, not the narrower native short-triple bank.
No new solved-state count or full-slice coverage is claimed. The gate is
finite but its exhaustive evaluation has not been run.

To check in the existing prepared Lean environment, from the repository root

```sh
LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean" \
  lean \
  -j1 -o /private/tmp/fto-check23/PricedSliceGate.olean \
  upper/construct23/PricedSliceGate.lean
```

The prepared path must contain the imported project `.olean` files, including
`MinimalTripleCatalogue` and `NamedSlicePortfolio`. The reported theorems
use only propext, Classical.choice and Quot.sound.


## Deterministic fixed-middle quotient

`pick_iff_action` proves that two affordable proper outer pairs have the same
selected spelling exactly when their labelled actions agree, with the middle
word and outer board fixed. `pick_complete` supplies an equal-action spelling
at no greater price. `picked_exact` uses that replacement inside the actual
physical word, retaining both external costs. `pickedGate_iff` and
`upper_of_picked` carry the criterion to all named slices.

This is a containment and uniqueness theorem for the exhaustive picker.
It does not establish containment of the native 706,752-action bank, change
the measured 15-source union, or establish any new solved slice. A narrower
implementation needs its own action-and-price containment proof. The
21-turn supply and two-turn global access remain open.
