# Token frontier snapshot

The source generator's token-only path uses the frontier's word and the
presence of each edge bucket. It does not use the labelled site permutation
or packed row after frontier construction. The experimental snapshot stores
only the word in each bucket, in original order. It is specific to
`source_frontier.cpp` and cannot be used by the full join engine.

The benchmark builds a deterministic frontier, loads its compact snapshot
twice, and compares both source outputs against fresh generation and the
pinned v2 hashes. Snapshot digest verification is timed separately. The
snapshot is temporary and removed on exit. A persistent deployment would need
a trusted digest and a fingerprint covering compiler, platform, source
dependencies, model and control, as in `source_cache.py`. A snapshot cannot
be treated as trusted simply because its header parses.

On this machine the fresh startup was 9.87 s. Snapshot load took 2.14 s
plus 0.08–0.22 s for hashing. Creating the snapshot took 11.51 s and
used 175,587,544 bytes. The two real source requests took roughly
2.5–3.2 s per process after startup. All outputs matched the pinned
hashes for sources 223564 and 341135. This saves cold-start time when
uncached sources require a new process. The existing source cache avoids
starting a generator on an all-hit workload, so this does not improve that
case. GPU scanning and global coverage were not measured.

Reproduce from the repository root with a fresh report path.

```sh
python3 -B lower/h200/repeated_edge/frontier_cache_bench.py /tmp/frontier-cache.json
```
