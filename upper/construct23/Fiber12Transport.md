# Transport of the slice-12 center fiber

The six readings at sites 36, 37, 39, 43, 41 and 44 separate all
576 paired-symmetry images of the center pattern in `Fiber12Scope.target`.
`Fiber12Transport.transport_separated` checks the finite fingerprint and
proves separation for arbitrary states with that center pattern. The paired
symmetry preserves legality and the charged turn bound. There is no
free-action assumption on other states.

For a concrete constructive control, use source 4 of ProjectedPalette and
the B shifts 2, 5, 3, 2, 0, 2. Encode the resulting state with the existing
five-turn access and selector. The cost is at most 5 + 6 + 5 = 16.
`witness_spec` checks its exact center pattern, legality and cost.
`witness_orbit` certifies 576 distinct legal states at cost at most 16.
The transported states need not all lie in slice 12. This result gives no
incremental credit against the historical global union.

The separation theorem also applies to the larger native 584,739-state
union in Fiber12Preflight.md, provided its individual physical membership
and cost claims are supplied. That would give 336,809,664 distinct
transported states. The native enumeration has not been imported into Lean
as a complete certificate, so this larger count is conditional.

From the repository root after building Fiber12Scope and ProjectedTarget

```sh
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
LEAN=lean
"$LEAN" -j1 -o /private/tmp/fto-check23/Fiber12Transport.olean upper/construct23/Fiber12Transport.lean
```

The kernel reports only propext, Classical.choice and Quot.sound.
