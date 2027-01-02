# Single B-segment substitution and dense masks

## Static cost review

For a route `prefix ++ u ++ suffix`, where `u` consists entirely of B
moves, replace only `u` by `v`. The existing
`CheckerSideSwap.eleven_native` supplies a B word of length at most 11
with the same full action on every bounded physical state. The caller
must use that equality at the actual state after `prefix`. The suffix
then starts at the same full state. The charged cost is
`prefix.length + v.length + suffix.length`, including any opening,
A turns, final tail and frame normalizer already present in those words.
If the original segment was shorter, retain it. The resulting bound is
`prefix.length + min u.length 11 + suffix.length`.

The 10-turn improvement requires the corresponding corner action to
differ from both identity and flip. `CheckerSideSwap.ten` supplies
equality of both the corner action and edge trits through the transported
algebra. Alternatively, `priced` or `priced_for` supplies an actual
radius-`d` witness with `d < 12`. A native distance estimate alone
does not establish the Lean premise. Matching only the edge projection
or a colored key is insufficient for universal substitution.

The unchanged-segment argument preserves the endpoint and cannot create
a new endpoint by itself. It can make an existing endpoint affordable
when the original literal word exceeded budget. If a replacement is
used to admit a newly enumerated prefix, apply the same cost to its
actual full word. If any neighboring segment or A turn changes, prove
the full endpoint equality separately. A prefix cap must be checked in
addition to the total cap.

## Dense update

A head of length 12 leaves radius 11. With a physically aligned
933,120-element B block and a certified radius-11 word table, the whole
translated block is covered in one argument. Radius 10 has 933,088
entries and leaves 32. Radius 9 has 930,631 entries and leaves 2,489.
These counts are the frozen numerical inputs of
`Fto.ArrivalTailCapacity.balls` and require the separate physical
histogram and action identification. They do not certify the table by
themselves.

Use `TranslatedBalls.Action.sparse` when an action and word table
already realize the block. Supply the cheap-ball bound for all
nonholes, the physical anchor, and individual charged repairs only for
the complement. `MultiArrivalBudget.covered` and `complement`
provide the existing union accounting. For split certificates,
`MaskedProduct.Bank.cover` requires a shared route-ID bit and soundness
of each projected mask. It does not turn arbitrary native bits into
proofs. `RangeBatch` and `Sliced.good` can batch physical replays but
still process packed lanes. Without a proved structural word table,
physical alignment or a sound mask construction, the current pipeline
needs explicit checked evidence for the newly claimed positions.
No new wrapper is required for these cases.
