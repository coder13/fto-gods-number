# Reusing generated source lists across batches

`source_cache.py` retains deterministic source lists under a fingerprint
of the compiler, platform, generator dependencies and puzzle inputs. Entries
are length- and SHA-256-checked on first use in each process. The six
previously pinned v2 source hashes are enforced where applicable. Publication
is serialized with a local file lock. Incomplete or corrupt entries fail
closed. The default capacity is 2 GiB per fingerprint, with 1 GiB of disk
space reserved. This is a local cache and its metadata must remain trusted.

`stage_cached_sources.py` creates source links and a hash manifest for
selected pairs. It builds the isolated deterministic generator locally and
starts it only on a cache miss. The links require the cache to remain in
place. To prepare a new selection, use fresh output paths.

```sh
P=lower/h200/repeated_edge
python3 -B "$P/stage_cached_sources.py" /tmp/fto-source-cache /tmp/fto-stage \
  --pairs 2 14 18 19
```

The output directory can be passed to the existing pair staging code with
the hashes from `source-sha256.json`. For new source IDs the hashes establish
local reproducibility, not independent cross-platform certification.
Final solutions still require dual-model replay.

## Measured scope

The high-reuse panel contains 11 real pairs, 22 source requests and four
unique source IDs. Both modes used one already-started persistent generator.
The per-pair mode regenerated and hashed each request. The cache generated
and hashed four files, then reused them for the other 18 requests. All
hashes matched, including a separate pinned v2 control. A modified file was
rejected. A fresh reader rehashed the four cached files successfully.

The timed run recorded 313.64 s per-pair, 8.61 s cached and 7.55 s for the
existing globally grouped unique-source approach. The first two timings
were taken in that order under changing shared CPU load, so the apparent
ratio is unreliable. Build and generator startup were 10.73 s and 45.85 s
in that run. A separate fresh-process cache read took 2.91 s. The grouped
baseline already avoids duplicate generation within a single run. The cache
is useful when independent batches repeat sources.

The complete frozen 48-pair schedule has 96 requests and 12 unique sources.
The unique source files total 1,937,327,672 bytes. This is an exact inventory
count, not a measured eightfold end-to-end improvement. No GPU was used and
no additional puzzle positions were certified.

Reproduce the bounded CPU benchmark with a fresh report path.

```sh
python3 -B lower/h200/repeated_edge/source_cache_bench.py /tmp/fto-cache-report.json
```

The report is `lower/h200/results/family-wave/source-cache-v11.json`.
The benchmark generates temporary files and removes them on exit.
