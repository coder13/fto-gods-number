# Synchronized checkerboard fibres

The Pi178 factorization separates two coordinate transitions for a
**shared** signed move. `SynchronizedFibres.lean` proves that a path with a
fixed label list splits into its two coordinate paths. A physical
realization must prove projection and lifting for each step. Under those
hypotheses, `Realization.reachable_iff` gives exact reachability in the
quotient. The existential choices may be separated at one step only when
the first neighborhood is independent of the label.

`SynchronizedPhysical.lean` charges the actual lengths of physical route
witnesses. It composes them and transfers an existing solution bound to the
lifted endpoint. This makes the distinction between free checkerboard
repositioning and paid turns explicit. The Pi178 coordinate neighborhoods
and physical lifting premises have not been instantiated in these files.
The theorem therefore does not certify the Pi178 census or a global bound.

`CheckerboardSandwich.lean` supplies a physical result using the existing
side-swapped shell. Any B–move–B route admits an equal full-state route
of at most 23 turns. When both outer corner actions are nonexceptional,
the bound is 21. The middle move is charged once. This is a fallback,
and it does not establish the sharper 17-turn Pi178 sandwich bound.

All three files passed Lean 4.37.1 with one thread. The first file's
splitting and lifting theorems use no axioms. The physical results use
only the standard axioms reported by Lean.
