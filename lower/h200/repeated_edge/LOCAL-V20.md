# Composing token relabellings

A source token appends up to five links to a stored frontier token. Each
append relabels the existing moves. The experimental generator composes those
relabelings once per part and uses a byte lookup for the stored moves.
The appended suffix and frame map are computed separately using the original
encoder. The scalar implementation remains the default.

The production adapter accepts `Generator(directory, mapped=True)`.
The cache fingerprint includes the compiled source dependencies, so the
mapped generator uses a separate cache namespace. Existing pinned hashes
are still checked when using the source cache.

On two pinned sources, 223564 and 341135, four requests per mode through
the production adapter gave median request times of 1.830 s scalar and
0.979 s mapped. Startup still took roughly 9–10 s. All output hashes
matched the pins. An additional frontier run compared each mapped token
directly against the scalar encoder. The separate buffered-write control
and raw timings are in the adjacent result files.

These timings include writing the source files. They exclude hashing from
request time. They do not measure GPU scanning, new coverage, or a global
search completion time. The source cache already avoids regeneration on
a hit. This change helps cache misses and does not change the search space.

Reproduce with fresh output paths from the repository root.

```sh
P=lower/h200/repeated_edge
python3 -B "$P/mapped_production_bench.py" /tmp/mapped-production.json
python3 -B "$P/buffered_source_bench.py" /tmp/mapped-audit.json --rounds 1 --audit
```

## Full frozen source schedule

The 12 unique sources in the 48-pair schedule total 1,937,327,672 bytes.
One alternating-mode production-adapter trial generated every source
twice. All scalar and mapped hashes agreed, and existing pins were
checked where present. Scalar requests took 11.220 and 11.079 s.
Mapped requests took 6.133 and 5.971 s. Startup took 9.449 and 10.203 s
respectively. This is one trial per mode, with two requests per trial.
The result does not measure the GPU or establish additional coverage.

```sh
python3 -B lower/h200/repeated_edge/mapped_production_bench.py \
  /tmp/mapped-all.json --all-sources --rounds 1
```
