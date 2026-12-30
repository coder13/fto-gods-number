# Lower bounds

A lower bound needs a legal position and an exhaustive exclusion of all shorter
solutions in the chosen metric. These command sources retain their existing
CMake target names.

| Source | Role |
| --- | --- |
| [fto_find_candidates.cpp](fto_find_candidates.cpp) | Search for difficult positions |
| [fto_benchmark_candidates.cpp](fto_benchmark_candidates.cpp) | Measure candidate search |
| [fto_mine_stabilizers.cpp](fto_mine_stabilizers.cpp) | Find useful move sequences |
| [fto_extract_cases.cpp](fto_extract_cases.cpp) | Turn results into repeatable test inputs |
| [fto_verify_cases.cpp](fto_verify_cases.cpp) | Verify a search threshold for each case |

The shared simulator, ranking, pruning and search kernels remain under
[`src/`](../src) and [`include/fto/`](../include/fto). The worker and
facilitator are under [`tools/`](../tools). The current case files live
in [`tests/cases/`](../tests/cases). See the [root guide](../README.md) for
commands and worker setup.

When comparing results with the ordinary FTO metric, check how solved frames
are handled. Excluding shorter paths to a fixed goal alone is insufficient
when the other eleven rotated solved states are free.
