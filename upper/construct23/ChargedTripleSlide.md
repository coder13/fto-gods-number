# Fixed-middle physical normalization

`ChargedTripleSlide.lean` proves the algebraic gate for fixed-middle
normalization. For outer-board words a,c,a',c' and the same middle word b,
`fixed_middle` characterizes equality of the two labelled 60-site actions
by outer-board words h,j satisfying

    j = b^-1 h^-1 b
    a' = a h
    c' = j c

Here equality means equality of the induced labelled-site action, not
literal spelling. The forward direction constructs h = a^-1 a' and
j = c' c^-1. The reverse direction is `slide`. Equality is valid on
every colored state by `same_run`. This is the double-coset relation used
by the native fixed-middle calculation.

`replace` and `in_context` charge actual outer word lengths and retain
the unchanged middle and arbitrary surrounding words. `shortest_no_slide`
proves that a globally shortest solution cannot have a cheaper certified
replacement of this kind. The concrete cost-neutral example checks the
identity `870 = 078` on all labelled sites.

These theorems establish the physical equivalence and price implication.
They do not certify the native catalogue's enumeration, the choice of its
lexicographic tie-break, or the presence of all required shortest
representatives in that catalogue. They also do not prove supply for every
legal state. The one-turn-middle obstruction remains valid.

Serial kernel check from repository root with prerequisites built

```sh
LEAN=lean
export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
"$LEAN" -j1 -o /private/tmp/fto-check23/ChargedTripleSlide.olean \
  upper/construct23/ChargedTripleSlide.lean
```

The principal results use propext, Classical.choice and Quot.sound.
