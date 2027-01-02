# Charged multi-run recognition

`MultiRunRecognition.keys_iff` proves equivalence between the physical
word route for a specified board schedule and independently priced labelled
keys. Each join uses the full physical state. The starting state must be
legal. The schedule may contain repeated boards or empty runs.
`keys_bound` reverses a certified route and charges its total budget.
The specification is finite at fixed budget and schedule, but does not
provide a fast search or establish that every target has a route.

`DoubleBWitness.key_certificate` instantiates the result on the 384-head
double-B family. The certified states and costs are those in
`DoubleBScores`; no additional coverage is counted. The full-slice
obligation remains finding affordable matching keys for every legal input.

Compile `AlternatingRecognition`, `MultiRunRecognition`, `DoubleBScores`
and `DoubleBWitness` after their dependencies, using `lean -j1` and the
project's dependency directories on `LEAN_PATH`. The double-B data and
reproduction instructions are in `DoubleBScores.md`.
