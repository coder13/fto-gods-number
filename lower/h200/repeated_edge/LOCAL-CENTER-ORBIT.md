# Exact centre-orbit filtering

The pooled scanner first matches an edge and one set of centre sites. It then
tests all 11,520 corner actions for each remaining candidate row. The optional
scanner first rejects rows whose other 12 centre colours belong to a different
orbit under those actions. The original predicate still checks every surviving
action.

The projected actions preserve the 12 selected sites. Their permutations form a
group of order 11,520. The index checks uniqueness, inverses and closure under
a generating set that reaches every listed permutation. Four colours appearing
three times each give 369,600 patterns and 66 orbits. The index uses a dense
24-bit pattern table. A pattern outside the target palette or balanced set
cannot match. Every bank is checked for the required palette and multiplicities.
Unsupported input fails closed.

## Measurements

The CPU comparison used pairs 0 and 38, both banks, and the first one million
real source tokens per bank. The four banks produced 42,052 candidate rows.
Only 831 survived the orbit test. Both scanners produced byte-identical sorted
outputs with 1,175 raw hits. Dual-model replay yielded 914 distinct positions
within this panel. No new global coverage is credited.

Three alternating CPU runs, including index construction and scanner input and
output, had median times of 7.44 seconds for the pooled scanner and 1.91 seconds
for the orbit scanner. The recorded ratio is 3.90×. Source generation,
compilation, and dual replay are outside those scanner times. The report
records compilation and verification separately. Times depend on host load.

All 96 banks in the frozen 48-pair plan passed the structural checks. The
validator also compared the stabilizer transport formula against exhaustive
matching for 288 constructed positive controls. The CPU benchmark's direct
transport experiment is optional and is not used by the CUDA scanner.

The CUDA path in `scan_replay_orbit.cu` has not been compiled or measured on
a GPU. No GPU speedup or global completion time follows from the CPU results.
The Lean theorem in `lean/Fto/Lower/CenterOrbit.lean` proves the generic
transport identity under group-action laws. The C++ table construction and
CUDA implementation are not kernel-linked to that theorem.

## Reproduction

From the repository root, with the frozen source files available locally

```sh
python3 -B lower/h200/repeated_edge/center_orbit_validate.py
python3 -B lower/h200/repeated_edge/stage.py 0 /tmp/fto-pair0 --limit 1000000
python3 -B lower/h200/repeated_edge/stage.py 38 /tmp/fto-pair38 --limit 1000000
python3 -B lower/h200/repeated_edge/center_orbit_compare.py \
  /tmp/fto-pair0 /tmp/fto-pair38 --verify --report /tmp/fto-orbit-report.json
```

Use fresh output paths. The validator compiles a CPU executable and generates
temporary headers. The comparison compiles both scanners for CPU execution.
The optional replay requires the existing physical model and native compiler.
