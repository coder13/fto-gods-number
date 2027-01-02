# Inverse physical replay

The verifier first replays the scramble on the native state and identifies
the resulting solved frame. It reconstructs the physical sticker state by
applying inverse turns to that frame, then compares its projection to the
input native state. Every physical generator is checked to be a permutation
with the declared inverse. Therefore applying the forward scramble to the
reconstructed physical state returns the selected physical goal. The optional
implementation omits this redundant forward pass. The original implementation
remains the default.

The standalone benchmark repeats the 24,937 frozen rows 16 times to make
timings measurable. These repeats add no coverage. On this machine the
median process time changed from 0.284 s to 0.215 s. Four malformed controls
were rejected by both implementations. The three-pair export pipeline
produced identical witness and union hashes, with median times of 1.241 s
for explicit chunk replay and 1.222 s for inverse physical replay. This
small difference is within the observed timing variation. Source generation
and GPU scanning were excluded. No global or GPU speedup is established.

Use `DualVerifier(3, reverse_physical=True)` to opt in. The scalar and
original chunked modes are unchanged.

Reproduce from the repository root with fresh output paths.

```sh
A=lower/h200/results/family-wave/repeated-edge-trial-v2/evidence.tar.gz
python3 -B lower/h200/repeated_edge/reverse_replay_bench.py "$A" /tmp/reverse-replay.json
python3 -B lower/h200/repeated_edge/reverse_pipeline_bench.py "$A" /tmp/reverse-pipeline.json
```
