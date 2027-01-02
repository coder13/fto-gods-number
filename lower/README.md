# Lower bounds

[Distance-23 evidence](proof23/README.md) · [Exclusion argument](proof23/argument.md) · [Search audit](FTO-LOWER-VERIFICATION.md) · [Shared search](h200/README.md) · [Experiments by subject](../docs/research/catalogue.md)

The historical `h200/` directory also contains constructive coverage studies. For interpretation and later corrections see the [research register](../docs/research/experiments.md).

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
[`native/src/`](../native/src) and [`native/include/fto/`](../native/include/fto). The worker and
facilitator are under [`native/tools/`](../native/tools). The current case files live
in [`tests/cases/`](../tests/cases). See the [worker guide](../docs/worker.md) for
commands and worker setup.

When comparing results with the ordinary FTO metric, check how solved frames
are handled. Excluding shorter paths to a fixed goal alone is insufficient
when the other eleven rotated solved states are free.

## Testing a regular FTO lower bound

Each of the 16 directed face turns costs one move. Use the **native** names
`R L U D F B BR BL` and a trailing apostrophe for the inverse. External
solver notation can have different face names and directions. The C++ tools
here solve against a single fixed goal. A regular FTO witness at distance
at least 24 requires excluding lengths **0 through 23** for all 12 goals.
An exact distance of 24 also needs a replayable 24-turn solution.

[frame_cases.py](frame_cases.py) translates one scramble into fixed-goal
cases. This shallow example runs from the repository root with Python 3 and
the CPU build. Each invocation of the adapter must use the same arguments.

```sh
mkdir -p data
python3 lower/frame_cases.py --scramble "R U F" --through 2 --reduce > data/frames.txt
build/fto_verify_cases --cases data/frames.txt --jsonl --proof-out data/frames.jsonl \
  --no-resume-checkpoint --no-default-pdbs --no-center-pdb --no-center-pair-pdb --no-vertex-pdb
python3 lower/frame_cases.py --scramble "R U F" --through 2 --reduce --check data/frames.jsonl
```

For each goal, the adapter checks a bijection of labels sending that goal
to solved. A label change commutes with every move, which permutes sites.
The translated start is the relabeled solved state followed by the original
scramble. Its extra prefix comes from [Frames.lean](../lean/Fto/Frames.lean)
and is replayed against [Data.lean](../lean/Fto/Data.lean) before use.
These turns construct a case and add nothing to its search budget. The
construction respects repeated center colors.

The optional `--reduce` flag checks the permutations in
[Generators.lean](../lean/Fto/Generators.lean) against all turns and goals.
It follows pairs of a position and a goal under these bijections. Two goals
share a search only if a composition fixes the **whole scrambled position**
and maps one goal to the other. Applying that composition and its inverse to
solution paths proves equality of the distances. Case names list the covered
frame indices. For example, `R` gives six classes. The scramble in
[current_lower_bound_ladder.txt](../tests/cases/current_lower_bound_ladder.txt)
gives twelve, so this reduction saves no searches there.

The report check reconstructs the cases and checks for one complete, fresh,
unassumed exclusion per class. It trusts the executable and any loaded
tables. It does not independently replay the search or certify a GPU run.
The example disables heuristics for a tiny test. An exhaustive depth-23
search would require substantially more work.

## Reading legacy artifacts

- Candidate rows and verifier cases use `goal_mode=fixed`. A heuristic
  estimate, a proposed case, or a partial benchmark cannot establish
  regular FTO distance. Candidate extraction accepts native text and JSONL.
  When there are no matches it exits with code 2 and leaves any output in
  place. Check the return code before using that path.
- A run with `--start-depth N` for positive N relies on prior evidence
  through N−1. Its negative rows use `conditional_no_solution_through`.
  A successful exact-depth case also depends on the skipped depths. A path
  shorter than the active iteration contradicts earlier exclusions and fails
  the case. An empty case shard or entirely skipped case is an error.
- Version 2 checkpoints bind the case, start and maximum depths and include
  a record checksum. GPU continuation also checks the ordered surviving
  prefixes before skipping work. Older checkpoints are ignored. Checksums
  guard against accidents only. Resume only from trusted runs with the
  same solver and validated tables. Keep the original logs and use
  `--no-resume-checkpoint` for independent reproduction.
- A `partial` row describes benchmark progress. Check the summary even on
  a zero exit status. The web monitor's historic fixed-goal maximum alone
  cannot establish a regular lower bound.

## Exhaustive search by groups of corner states

The [H200 worker](h200/README.md) tests up to 11,520 corner arrangements
for a common edge and centre configuration. The [Lean proofs](LEAN.md)
specify the exclusions, stabilizer reductions, legal witnesses and shard
coverage needed for a lower bound of 24. The [worker checks](h200/smoke.log)
and [Lean tests](lean-check.log) cover small examples. We have no complete
depth-23 exclusion.

## CPU regression tests

```sh
cmake -S . -B data/lower-build -DFTO_ENABLE_CUDA=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build data/lower-build --target fto_verify_cases fto_find_candidates fto_extract_cases
python3 -B lower/test_lower.py data/lower-build
```

The tests compare shallow search against unpruned breadth-first distances,
replay solutions, exercise candidate extraction and checkpoint handling,
and check all eleven nonidentity solved frames. Each rotated goal passes
a fixed-goal exclusion at depth zero and fails the full regular exclusion.
