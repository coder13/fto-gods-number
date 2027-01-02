# Replaying both FTO models on the GPU

On 31 December 2026, the [new implementation](family_wave_pipe.cu)
processed 12 held-out lists **3.84 times faster** with shared tables
already built. On a fresh machine, including compilation and setup,
the estimated improvement for the 12 lists and two controls was **1.85
times**. The twofold target passed for sustained work and failed for
a cold start. Both implementations produced the same coverage.

| Lists | Input scrambles | Complete blocks | Old time | New time | Speedup |
|---|---:|---:|---:|---:|---:|
| Four smaller | 52,227,353 | 29,348,404 | 17.97 s | 4.62 s | 3.89× |
| Four middle | 77,245,433 | 44,689,432 | 26.46 s | 6.79 s | 3.89× |
| Four larger | 112,693,173 | 63,292,092 | 38.84 s | 10.26 s | 3.78× |
| **Held-out total** | **242,165,959** | **137,329,928** | **83.27 s** | **21.68 s** | **3.84×** |
| Two earlier controls | 37,311,929 | 21,006,233 | 12.64 s | 3.16 s | 4.01× |

The warm times sum measured per-list costs for factor generation,
data movement, replay, sorting, scanning, writing evidence, checking
the solutions in both models and hashing the certificates. The 14
input lists were generated and hashed once. Both methods are charged
the same measured generation time. The input hash pass, 2.99 seconds
for 14 lists, is shared setup. Even charging all of it to the 12
held-out lists in both methods gives 3.50×. This is a single paired
trial, with GPU replay first. There is no estimate of run-to-run
variance for this panel.

The old implementation used four host threads to replay and pack
the inputs. The new one uses one warp per scramble, tracing the
original and inverse site permutations in both the 60-site and the
72-sticker models. It checks their agreement, the expected edge
configuration and the corner rank. It uses the same GPU sort and
coverage calculation as the old version. The tables stay on the
device across lists. Each list uses eight continuations.

On the 12 unseen lists the old CPU packing stage took 60.71 seconds.
Device replay took 0.379 seconds, excluding transfers. The main scan
took 1.97 seconds in either method. **Input generation now dominates**
at 14.73 seconds of 21.68. Certificate verification and output hashing
took 2.90 seconds. The remaining time includes transfers and allocation.

## What counted

The [preselection](family_wave_pipe_select.cpp) uses a fixed seed, 72
edge representatives of stabilizer order one and 30 of order two.
It ranks the two groups separately by factor count, takes thirds and
selects one symmetric list and three ordinary ones per third before
testing any solutions. Lists with more than 32 million inputs or fewer
than 72 fresh asymmetric edge slices on any continuation were excluded.
This selected panel is not a random sample of the full puzzle.

Of 1,398,501,854 blocks touched, 137,329,928 were complete through 23,
including 1,067,569 extra completions from [replacement rules](family_wave_strip.md)
beyond the simplified joins. The touched blocks still had
2,403,345,389,718 missing positions, before symmetry reduction. Missing
positions could have other solutions. These counts do not establish
optimal distances.

For each continuation, a complete block has 81 edge slices with 11,520
positions each. At a given edge permutation, different blocks in the
same continuation are disjoint. To avoid crediting any duplicates under
symmetry, count only the first occurrence of each edge orbit with trivial
stabilizer, visiting the two controls before the held-out lists. This
leaves 7,683 of 7,776 held-out slices. The complete blocks contribute
at least **126,629,346,228,480 distinct position orbits** within this
panel after removing overlap with its controls. This count does not
subtract unrelated historical searches. Dividing by 933,120 gives a
conservative rate equivalent to 6.26 million blocks per second versus
1.63 million before. Both methods count the same orbits, never twice.
These blocks cross ordinary family boundaries. There is no global
completion forecast from this trial.

## Verification and costs

The [CPU reference](family_wave_pipe_oracle.cpp) groups within palette
rows and uses a separate gap calculation. Larger inputs exposed an
18-bit group index limit, widened to 26 bits before completing the
reference. The [native audit](results/family-wave/pipeline/audit.log)
checks all 1,067,569 new certificates against the two puzzle models.
The [prior controls](results/family-wave/strip/audit.txt) add 85,554.
All 112 groups on each device path matched the CPU counts, gap
checksums, successful block checksums and replayed certificate hashes.
No new Lean coverage theorem is claimed.

On a single Secure A40, the [runner](family_wave_pipe_bench.py) took
175.63 seconds for both methods including 76.23 seconds shared startup
and input generation. The old path alone added 87.16 seconds, the new
path 12.25. Thus the estimated cold times from runner launch are 163.38
and 88.48 seconds, respectively. The measured rental included boot,
upload and cleanup, with no time charged twice. It lasted 227.25 seconds,
from 4:49:41 to 4:53:28 PM Pacific. The GPU cost estimate at $0.59 per
hour is $0.0373 before disk and billing adjustments. Deletion was verified.
The new GPU executable averaged 56.85% utilization across 54 samples,
with 22 at or above 90% and 2,193 MiB peak memory. This did not meet
a sustained 90% utilization target. The compiler emitted array offset
diagnostics in included CPU routines. Both output checks passed.

## Reproduction

[Plan and expected hashes](results/family-wave/pipeline/plan.json) ·
[Trial log](results/family-wave/pipeline/trial.log) ·
[Computed totals](results/family-wave/pipeline/result.json)

In `lower/h200`, run `python3 -B family_wave_pipe_report.py` to rebuild
the summary. To regenerate the panel and benchmark archive, use
`python3 -B family_wave_pipe_stage.py ../../data/pipe-fresh` with a fresh
directory on a matching Mac toolchain. The generator records tie choices
so Linux can recreate the same scrambles. For the GPU comparison,
extract the archive in an empty directory with CUDA 12.8, an A40, Python 3
and g++, then run `python3 -Bu family_wave_pipe_bench.py`. No rental is
started by these commands.
