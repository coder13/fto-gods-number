# Recognition of the indexed physical B orbit

`FullBRecognition.lean` extends the fixed-head/exit certificate in
`FullBPhysical.lean`. It recognizes the same 933,120 distinct physical
endpoints (11,520 corner cores × 81 trits), each legal and solvable in
at most 16 moves (4 entrance + 11 B + 1 exit).

On a legal state, the 24 corner sites determine a unique core. The
12 pulled-back edge-ring readings determine at most one trit. After
these tests, the remaining physical sites must match the indexed
endpoint. Repeated center colors are allowed. The proof checks the
whole state, so matching just the corners and edge rings is insufficient.

`indexed_test` is the exact recognition equivalence, `trit_unique`
proves uniqueness of the trit, and `indexed_bound` supplies the
16-turn certificate. `access` charges the actual preceding move word
and transfers through a goal-preserving paired symmetry. Thus an
access word of length at most 7 gives a bound of 23 when the full
physical test succeeds. `sample_recognized` links the first frozen
native export row to this orbit through the existing model bridge.

This is a recognition theorem for the frozen entrance/exit, not a
proof that every legal state can reach it within seven turns. No new
states are claimed beyond the existing indexed orbit. Native search
and the finite export-to-model audit remain separate from the kernel
proofs.

From the repository root with the dependencies built and their
olean directory included in LEAN_PATH, run

    lean -j1 upper/construct23/FullBRecognition.lean

The theorem's `#print axioms` checks report only standard Lean axioms.
