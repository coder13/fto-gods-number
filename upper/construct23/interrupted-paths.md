# Padding interrupted checkerboard paths

`InterruptedPaths.lean` formalizes exact-length interruption padding in
native FTO moves. `via` allows arbitrary free-side words before and after
one paid move. If the paid moves are inverse-closed, replacing a paid move
by its inverse twice preserves the full endpoint and adds one interruption.
A zero-interruption path can instead insert a cancelling pair, then pad.
`at_most_exact` retains the free suffix and covers all lengths up to k for
k ≥ 2, assuming at least one paid move exists.

This supports searches over exactly five or six interruptions. It does not
bound the number of free-side turns and cannot establish unrestricted
distance exclusion. Lean 4.37.1 checked the file with one thread.
