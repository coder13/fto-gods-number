# Composing scramble generation actions

The [local experiment](family_wave_stream.cpp) composes the frame changes
for each five-turn factor once. A lookup maps each byte of the shared
eight-turn lift through that action. The appended moves and frame are
then encoded in the same order as the original generator.

Two passes compared every output with the frozen [A40 panel](results/family-wave/pipeline/plan.json).
All 279,477,888 tokens, including 242,165,959 held out, matched.
For the held-out lists the original generation took 9.597 and 9.469 s.
The composed version took 1.166 and 0.974 s including planning.
These are in-memory Mac timings. They exclude common setup (11.38 s),
the additional 0.48 s preparation, I/O, GPU replay and verification.
The original A40 benchmark and its artifacts remain unchanged.
The new generator has not been measured on an A40.

The old benchmark counts only complete blocks for its conservative
orbit credit. Partial coverage can be bounded by subtracting all
reported gaps from the capacity of retained free edge slices, provided
the gap total includes all slices. The resulting lower bound may be
loose. No global union with other batches has been established.
