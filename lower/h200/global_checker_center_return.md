# Obstruction to a uniform centre-first split

A standard two-phase estimate first solves the named centres and then
solves the remaining state. The centre projection has maximum distance
12 to the solved frames in the separately computed centre census.
A 12-turn uniform bound for the second phase is impossible, even
allowing arbitrary face turns during that phase.

## Counting argument

Write (s) for the solved centre colouring. If a target with centres
(s) can be reached from a solved frame (f) in at most 11 turns,
split the route into (u v^{-1}), with (|u|\leq6\) and
(|v|\leq5\). Each half can be normalized independently: adjacent
turns of the same face combine, and commuting adjacent faces can be
ordered. These reductions terminate by length and then lexicographic
order and preserve the labelled action. In the centre projection the
necessary equality is
[
  f.u = s.v.
]
Each matching pair determines at most one full coloured target for that
frame. Counting pairs with multiplicity is therefore a safe upper bound
on distinct reachable targets. The native enumeration includes all 12
frames and every normalized half of length at most the respective limit.
It gives 717,393 matching pairs. A second run with halves 6+6
counts 7,850,193 pairs, bounding the 12-turn inventory.

For the opposite bound, the checked full labelled group has order
158,260,810,061,489,362,698,240,000,000. Its action on the two centre
site palettes has order at most ((12!/2)^2), since every generator
preserves both palettes and is even on each. The kernel thus has at
least 2,759,049,216,000 elements. These give distinct coloured states
with solved centres. The corner projection has 11,520 permutations and
11,520 distinct corner colourings; the edges have unique labels. With
the centre sites fixed, two different kernel elements must differ in
the corner or edge action, so their coloured states differ.

Consequently some centre-solved states need at least 13 unrestricted
turns to reach any solved frame. The uniform sum of a 12-turn centre
bound and a residual bound of at least 13 is at least 25. This does **not**
exclude adaptive routes of total length 23, or prove that any full
state needs 24 turns.

## Verification scope

Run from the repository root:

```sh
python3 -B lower/h200/global_checker_center_return.py
python3 -B lower/h200/global_checker_center_return.py --half 6
cd lean
lake env lean Fto/Lower/CenterReturn.lean
```

The Python driver checks native turn relations, the normalization grammar,
centre parity, corner colour faithfulness, edge parity and a deterministic
Schreier certificate for the full group. A separate Python enumeration
checks the C++ counter at depths 3+4. The full 5+6 count is computational.
The Lean file proves the abstract matching-halves identity and phase
budget implication. It does not formalize the concrete group order,
enumeration, or centre-distance census.
