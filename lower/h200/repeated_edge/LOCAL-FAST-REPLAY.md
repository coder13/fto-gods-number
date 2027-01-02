# Validated replay tables and selective preparation

The experimental `scan_replay_fast.cu` checks each forward/reverse table pair
once on the host. Each forward lookup is a permutation of the 60 sites and
the reverse table is its left inverse. The original per-site reverse walk
therefore cannot fail for valid keys. The fast path retains token validity,
edge matching and the original final centre predicate. The generic round-trip
statement is proved in `lean/Fto/Lower/ReplayTables.lean`.

The optional centre-orbit test is described in LOCAL-CENTER-ORBIT.md. The fast
scanner uses it with the validated forward tables. A further selective
preparation experiment is enabled by `FTO_ORBIT_SELECTIVE=1` for singleton
source groups. It first checks the edge and first centre key, and reconstructs
the other sites only on a candidate. Its measured advantage over full fast
preparation was inconsistent, so full preparation is the default.

## Results

The shared-source comparison used all 48 frozen pairs, 96 banks and 12 distinct
source files, with the first 100,000 tokens per source. The original pooled
scanner took 14.438 seconds and the fast scanner took 1.459 seconds on one
CPU run each. Their sorted output hashes matched in every bank. Both produced
3,602 raw hits. Dual-model replay gave 2,785 distinct positions within this
panel. No global coverage is credited.

Setup including source digest checks and input generation took 10.706 seconds.
Dual replay, compilation of its verifier and export took 13.037 seconds.
Using these shared measured stages gives 38.18 seconds for the baseline and
25.20 seconds for the fast path, about 1.52×. These are accounted totals
excluding scanner compilation, not separately timed end-to-end runs.

On two pairs at one million tokens per bank, the comparison script interleaves
three repetitions of the baseline, orbit-only, fast full preparation, and
selective variants. All outputs matched. The fast full-preparation median
was 7.83× faster than the baseline scanner in the recorded run. Host load
varies and this is not a GPU speedup. The report includes the individual times.

The CUDA path remains uncompiled and unmeasured. No GPU was rented. These
results do not establish a 720-hour global schedule or new full-family proofs.

## Reproduction

From the repository root, with the frozen source files available

```sh
python3 -B lower/h200/repeated_edge/center_orbit_all_compare.py \
  --tokens 100000 --verify --report /tmp/fto-all-fast.json
python3 -B lower/h200/repeated_edge/stage.py 0 /tmp/fto-fast-pair0 --limit 1000000
python3 -B lower/h200/repeated_edge/stage.py 38 /tmp/fto-fast-pair38 --limit 1000000
python3 -B lower/h200/repeated_edge/center_orbit_compare.py \
  /tmp/fto-fast-pair0 /tmp/fto-fast-pair38 --verify --report /tmp/fto-fast.json
```

Use fresh output paths. The generic Lean proof does not establish the
correctness of the C++ or CUDA implementation. The CPU differential and
dual-model checks provide empirical evidence for the tested inputs.

## Reusing preparation during replay

The optional `--cache-preparation` mode retains the immutable body lists and
job alignments created during setup for reuse by the dual verifier. Across the
same 48 pairs, it produced identical output hashes, per-pair counts and 2,785
distinct panel positions. The cache served 48 body and 96 job lookups.

In one additional run, setup took 12.588 seconds and verification took 8.104
seconds, compared with 10.706 and 13.037 seconds in the uncached run. Fast
scan time was 1.613 seconds. The accounted fast total was 22.31 seconds versus
25.20 seconds previously, excluding scanner compilation. The runs occurred
under different host load, so this is a preliminary comparison. Cached
preparation uses additional memory and remains opt-in.

```sh
python3 -B lower/h200/repeated_edge/center_orbit_all_compare.py \
  --tokens 100000 --verify --cache-preparation --report /tmp/fto-cache.json
```

Caching repeated native replay of identical state and scramble pairs is also
available through `--cache-play` with `--verify`. The bounded LRU holds
32,768 entries. On the same 48-pair panel it recorded 3,467 hits and 7,339
misses. All output hashes and per-pair coverage matched the uncached run.
Verification took 4.73 seconds in that run, compared with 8.10 seconds with
only prepared jobs cached. These single runs had different host loads.
The cache remains opt-in and has no effect on the physical verifier.

```sh
python3 -B lower/h200/repeated_edge/center_orbit_all_compare.py \
  --tokens 100000 --verify --cache-preparation --cache-play \
  --report /tmp/fto-play-cache.json
```
