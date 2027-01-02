# Local source and replay experiments

No GPU or network was used. The frozen A40 evidence is unchanged.

## Replay

`replay_bench.py` alternates the original and cached itemgetter permutation
gather over the same three full-list receipts. It checks byte-identical
decompressed witness exports and matching bank masks. Both native and
72-sticker checks remain active. Median all-in replay/export time was 4.770 s
for the original and 2.859 s for the candidate, a 1.67× improvement over
three rounds. This measures replay on saved receipts, excluding GPU scanning
and source generation.

## Source generation

`source_stream.cpp` keeps the deterministic v2 frontier resident, accepts
successive source IDs and emits only the right lists used by this experiment.
`source_bench.py` compares three separate cold processes with one persistent
process on identical six source lists. Every output is checked against its
pinned v2 SHA-256 and token count. Two alternating rounds took 47.206 and
40.632 s cold-per-pair, versus 21.240 and 20.453 s persistent. Compilation
is excluded and file hashing is included. The v2 benchmark already shares
one build across its three pairs, so this is a gain over independent jobs
and across successive requests, not a demonstrated 2× improvement over v2.
A production scheduler should deduplicate source IDs, keep the producer
alive for a bounded job, and reuse already hash-verified lists across edges.
Memory remains occupied while the producer is alive.

## Reproduction

From `lower/h200` with fresh output paths

```sh
python3 -B repeated_edge/replay_bench.py \
  results/family-wave/repeated-edge-trial-v2/evidence.tar.gz /tmp/replay.json
python3 -B repeated_edge/source_bench.py /tmp/source.json --cycles 2
```

The local reports are adjacent to the frozen trial evidence. These timing
results apply to the selected panel and do not establish global coverage or
a full-census runtime.
