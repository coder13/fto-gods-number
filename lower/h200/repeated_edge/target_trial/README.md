# Bounded target search

This experiment searches fixed prefixes followed by at most seven moves.
It uses exact corner and six-edge projection distances as admissible gates.
It covers the selected prefix and normal continuation grammar only. An
exhausted task does not exclude other prefixes or establish distance 24.

The frozen preflight used 64 hash-selected states from the 18,070-state
reconciled snapshot (target bytes SHA256
`9ce5f45d24ccaa85c17c5b7c4855d7b3458225e566570e81fd406bdffa785743`).
Other partial inventories were not exhaustively reconciled. There are 512
prefixes at each of the 23- and 24-turn limits per target and 16 planted
controls. The CPU oracle exhausted all 65,536 target tasks, with zero hits.
It visited 32,428,076 and 32,288,308 nodes at the respective limits.
The controls in this payload exercise the solved root. The separate
`selftest.py` compares 64 shallow searches against physical enumeration,
including nontrivial paths.

Build locally from a TSV of identifier and 60-byte state hex:

```sh
python3 -B lower/h200/repeated_edge/target_trial/build_payload.py targets.tsv NEW_DIR
python3 -B lower/h200/repeated_edge/target_trial/selftest.py NEW_DIR/prepared/tasks-edge.bin NEW_DIR/cpu-search
```

The corrected source SHA256 is
`98261373b7524a30a65b736b5d8e768150d638fdf9e1b5a5701128ace4e7594c`.
The task SHA256 is
`12116316883b8eded9c7c0d03a717d533aa7afe87ef59af71107fa308511aef7`
and CPU result SHA256 is
`7d5b2c2f6adf075d917ba534d373f482ae23b274b07e38185a73bec751a1bf8e`.
These hashes apply to the frozen input above. Archive hashes also depend on
archive metadata. The remote runner compares each complete output to the
CPU oracle digest. Verify positives locally with `verify.py`.

The first 4090 startup failed at CUDA compilation. After the portable
popcount correction and direct user approval of the 4090 upload, the retry
compiled and all three GPU outputs matched the CPU oracle. Warm kernels took
99.585 and 99.757 ms; the retry pod was deleted and independently confirmed
absent. See `lower/h200/results/target-4090-trial` for receipts and authorization.
This was a restricted fixed-prefix search, not a distance exclusion. The
historical controllers require fresh authorization for any new rental.

## Local experiments after the trial

`search_corner_goal.cu` checks the full goal only when the corner distance is
zero. Every goal has zero corner distance by construction of the distance
sources in `prepare.py`. This variant matched the full CPU oracle and 64
independent physical controls. Alternating CPU subprocess medians were 3.630s
and 2.387s. GPU performance is unmeasured.

`transposition_probe.cpp` found no repeated full-state/last-move/remaining-budget
keys in 4,096 stride-selected tasks. `gate_cache_bench.cpp` found the direct
edge-bound cache slower on this input. `rank_transition_bench.cpp` carries
six-edge ranks through a 42.6 MB transition table. It matches the gated search
byte-for-byte but showed no clear further CPU speedup. Its mode 0 is the
corner-gated baseline and mode 1 uses carried ranks. These experiments add no
coverage. Results and timings are in `lower/h200/results/target-4090-trial`.

For a locally rebuilt `tasks-edge.bin`, compile each C++ benchmark with
`clang++ -O3 -std=c++17 SOURCE -o /tmp/fto-bench`. Run the transposition probe
with the input path and stride `16`, the gate-cache benchmark with the path
and stride `1`, or the rank-transition benchmark with just the path.
