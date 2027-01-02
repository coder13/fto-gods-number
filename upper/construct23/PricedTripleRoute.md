# Charged short-triple recognition

For any legal start with a displayed proper alternating board schedule of at
least 12 nonempty runs and at most 23 moves, `forced_keys` extracts a contiguous
three-run segment with middle cost ≤2 and outer costs summing to ≤5. The
actual prefix, three words and suffix concatenate to the original schedule.
The prefix and suffix are charged at their displayed lengths. The middle
segment's endpoint is the full physical `run` state, and `keys` charges the
sum of the three actual word lengths. No cancellation or shortest-word
hypothesis is needed. `bank` contains the literal triple.

`PricedTripleBound` proves the combinatorial claim by kernel-checked local
inequalities in a finite backward table, clipping each positive run price
to 6. `PricedTripleRoute` connects this to the board words and physical
execution. This is a recognition implication, not a proof that every input
has a 12-run route or that the bank supplies a complete slice.

## Selected control and exact overlap

`PricedTripleControl.control_triple` instantiates the implication on the
existing B03 target `chosenTarget 16`. `control_schedule` transports its
actual 21-turn, 12-run schedule. `control_selected` checks membership of
named slice 12 in the same frame as the palette. `outside_palette` uses
the physical correlated-sticker obstruction after decoding the target to
exclude all 15 B-only source orbits. `chosen_bound 16` supplies the ≤21
certificate. No claim of novelty relative to other inventories is made.

The existing palette is nodup with length 13,996,800. Adjoining this one
control gives exactly 13,996,801 distinct fixed-frame states in slice 12,
an increment of one against the palette alone. The slice has at least
1,019,744,590,233,600,000 states, leaving at least
1,019,744,590,219,603,199 outside this explicit union. This is not the
residual of all possible triple joins or of the global inventory. Neither
the full triple language's overlap nor the remaining slice supply is proved.

## Kernel checks

From the repository root, with the existing prerequisite .olean files on
`LEAN_PATH`, check serially as follows. Replace the paths for your installation.

```sh
LEAN=lean
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
for name in PricedTripleBound PricedTripleRoute PricedTripleControl; do
  "$LEAN" -j1 -o "/private/tmp/fto-check23/$name.olean" "upper/construct23/$name.lean" || exit 1
done
```

The reported axioms are `propext`, `Classical.choice`, and `Quot.sound`.
The native canonical triple census is a separate computation. Its
canonicalization and coverage are not imported as a theorem here.
