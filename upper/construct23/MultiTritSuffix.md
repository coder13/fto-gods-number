# Variable B trits and short exits

`MultiTritSuffix.lean` certifies 96 additional fixed-frame families
in the literal selected slice. Each permits all 11,520 corner cores.
The new families contribute 1,105,920 distinct physical states.
Together with the 81 families of `MixedSliceTranslations`, the checked
disjoint union contains 2,039,040 states within 23 turns.

The new families have respective turn bounds 17 (2 families), 20 (5),
and 21 (89). These are certificate prices, not optimal distances.
`combined_injective` proves the disjoint physical union and
`combined_spec` proves legality, slice membership and the 23-turn
bound. The physical edge readings separate the 96 families from one
another and from the previous 81. Within each family the B core
endpoint and subsequent move word are injective.

The reusable `off` and `slice` lemmas permit an arbitrary B trit
and exit word. Their safety premise keeps the twelve selected
readings off the core-sensitive tips. The control word then suffices
to check the slice. Every core is priced through the full B diameter
at eleven turns, so the four head turns and one fixed tail turn
make the initial cost sixteen. The variable exit is charged in full.

The finite native search used normalized suffixes through depth five,
81 projected B trits and a tip-safety filter. It found 96 distinct
edge readings outside the previous 81. This search is a candidate
generator. The Lean checks establish the 96 retained families and
their disjointness, independently of search completeness.

No other historical inventory, symmetry images or access routes are
included in the novelty count. The full named slice still requires
a proof of the remaining coverage. The construction has a fixed
head and fixed selected slice; it does not imply the global bound.

## Reproduce

After building `MixedSliceTranslations` and its dependencies, include
their oleans and `lean/.lake/build/lib/lean` in `LEAN_PATH`.

```sh
lean -j1 -o "$OUT/MultiTritSuffix.olean" upper/construct23/MultiTritSuffix.lean
python3 upper/construct23/multi_trit_suffix_probe.py --audit
python3 upper/construct23/multi_trit_suffix_probe.py --edges 5 > /tmp/multi-trit-edges5.json
```

The audit records the Lean source hash, control words, physical edge
readings and prices. The kernel reports only propext, Classical.choice
and Quot.sound for the combined results.
