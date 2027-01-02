# Two-turn middle obstruction

The legal solved state followed by moves `0 3 4 0` is a charged
three-run action, with board costs 1, 2, 1. In the repository move
index convention, sites 24 and 27 of its endpoint have values 35 and
29. No proper three-run word with middle length exactly one and total
length at most four reaches that colored endpoint from solved, in
either board orientation. The proof checks those two sites for all
17,408 candidate spellings in the kernel and reduces arbitrary
spellings to the three possible length patterns 111, 112, 211.

`not_covers_one_middle` and `no_one_middle_catalogue` therefore refute
the universal *local*, charge-preserving containment hypothesis
`coversRaw` for any middle-exactly-one catalogue. This applies even
before other catalogue filters. It does not prove a 23-turn
counterexample, nor rule out replacement using surrounding moves,
different route shapes, or a target-specific argument. The raw
fallback in `PhysicalRunDecomposition` remains complete alongside the
≤11-run branch. The native catalogue still provides sound positive
witnesses.

Kernel check from repository root with prerequisite oleans available

```sh
LEAN=lean
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
"$LEAN" -j1 -o /private/tmp/fto-check23/MiddleTwoObstruction.olean \
  upper/construct23/MiddleTwoObstruction.lean
```

The reported axioms are propext, Classical.choice and Quot.sound.
