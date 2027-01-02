# Complete raw fallback for charged short triples

`PhysicalRunDecomposition.lean` splits any move word into maximal board
runs, preserving the word and proving properness. `within_split` establishes,
for a legal full state, that a ≤23 solution exists exactly when either a
≤11-run solution exists or a charged raw triple with arbitrary physical
prefix and suffix reaches a goal. The triple has middle length ≤2 and outer
length sum ≤5. `bank_iff` specifies the raw word bank exactly.

`raw_fallback` retains a complete unfiltered fallback. `selected_sound`
certifies positive hits in any retained catalogue. To use a smaller catalogue
for a negative decision, `selected_exclude` also requires `coversRaw`,
a charge-preserving replacement on the same full physical state. It permits
a different triple with no greater displayed length. This sufficient
condition has not been proved for the native 706,752-action catalogue.
The native middle-exactly-one restriction and two-run dominance filter do
not establish coverage of all middle-up-to-two raw words. No negative
decision from that catalogue alone is justified. Even with containment,
the ≤11-run branch must separately be excluded.

This is a recognition theorem, not a new solved-state inventory. No
incremental full-state coverage or whole-slice certificate is claimed.
No native enumeration was repeated.

Serial check, with the prerequisite oleans already on the path

```sh
LEAN=lean
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
"$LEAN" -j1 -o /private/tmp/fto-check23/PhysicalRunDecomposition.olean \
  upper/construct23/PhysicalRunDecomposition.lean
```

The main equivalence and exclusion theorems use only propext,
Classical.choice and Quot.sound.
