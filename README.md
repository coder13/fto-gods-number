# Full FTO God's-Number Foundation

This is a proof-oriented native C++17/CUDA foundation for regular Face-Turning
Octahedron work. It is intentionally not a full God's-number proof yet.

The first milestone provides:

- geometric full FTO move tables for `R L U D F B BR BL` and inverses
- regular-center color state, not labeled pure-center state
- exact 12-edge even-permutation rank/unrank (`12! / 2`)
- vertex raw/canonical rank scaffolding with the expected canonical count of 960
- regular-center orbit rank/canonical helpers
- exact in-memory center-orbit PDBs, one per 12-center orbit
- edge pattern database storage/generation code
- edge PDB sidecar metadata with checksums for generated artifacts
- an admissible IDA* scaffold using `max(edge, vertex, center)` projections
- proof-oriented solver controls for move ordering and expected-depth checks
- a batch verifier for reusable hard-position case files
- a deterministic random candidate finder for harder-state hunting
- a small CLI and test executable

Large generated tables belong in `data/` and should not be committed.

## Build

PowerShell:

```powershell
.\build.ps1
```

That script uses `cmake` from PATH when available, and otherwise falls back to
Visual Studio's bundled CMake. If you just installed CMake and `cmake` is still
not found, open a new terminal or restart the app so it picks up the new PATH.

## Quick Checks

```powershell
.\build\fto_tests.exe
.\build\fto_tool.exe info
.\build\fto_tool.exe solve --scramble "R U F" --max-depth 6
.\build\fto_tool.exe solve --scramble "R U F" --max-depth 3 --expect-depth 3
.\build\fto_tool.exe solve --scramble "R U F" --max-depth 2 --expect-no-solution-through 2
.\build\fto_verify_cases.exe --cases tests\cases\shallow_cases.txt
.\build\fto_find_candidates.exe --samples 1000 --scramble-length 30 --keep 10 --seed 20260504
.\build\fto_tool.exe edge-pdb --max-depth 4 --out data\edge_d4.pdb --byte --gpu --validate
```

The solver uses exact in-memory vertex and center-orbit PDBs by default.
Disable them when comparing search behavior:

```powershell
.\build\fto_tool.exe solve --scramble "R U F" --max-depth 3 --no-vertex-pdb
.\build\fto_tool.exe solve --scramble "R U F" --max-depth 3 --no-center-pdb
.\build\fto_tool.exe solve --scramble "R U F" --max-depth 3 --no-move-ordering
```

`--expect-depth N` makes the command succeed only when IDA* proves an exact
optimal solution of depth `N`. `--expect-no-solution-through N` makes the
command succeed when the search proves there is no solution through that depth.
These are meant for scripted hard-position verification runs.

For repeatable batches, use `fto_verify_cases`. Case files are pipe-delimited:

```text
name|max_depth|expect_depth|expect_no_solution_through|scramble
three_move_RUF|3|3||R U F
three_move_RUF_lower_bound|2||2|R U F
```

Each case must provide exactly one expectation. Text output is human-readable;
add `--jsonl` for one JSON object per case plus a summary object. Reports
include state signatures (`edge_rank`, `vertex_raw_rank`, `center_ranks`),
node counts, depth proof status, and the solution when found.

## Candidate Search

`fto_find_candidates` samples random scrambles with a deterministic seed, dedupes
by coordinate signature, and keeps the states with the largest admissible lower
bound from the enabled heuristic stack:

```powershell
.\build\fto_find_candidates.exe --samples 20000 --scramble-length 45 --keep 25 --seed 42 --jsonl
```

Add `--prove-max-depth N` to run IDA* on the kept candidates. If a candidate is
not solved through that depth, the tool emits a verifier-ready lower-bound case:

```powershell
.\build\fto_find_candidates.exe --samples 5000 --scramble-length 35 --keep 10 --prove-max-depth 6
```

The emitted `lower_bound_case` and `exact_case` fields use the same format as
`fto_verify_cases`, so promising lines can be pasted into a case file directly.
`lower_bound_case` uses the strongest available lower-bound certificate from
the heuristic and optional shallow proof.
This is not yet a sophisticated hard-state search, but it gives us a repeatable
pipeline for random-scramble baselines and regression candidates.

The center projection is two exact `369,600`-state byte tables. Each orbit has
diameter `8`, and the two orbit distances are combined with `max`, not `sum`.

The full edge PDB has `239,500,800` entries. Exact full tables should use byte
format because edge distances may exceed 15. The 4-bit format is still available
with `--nibble`, but it is only valid for shallow/debug tables through depth 15.

Edge PDB generation writes a sidecar metadata file by default:

```powershell
.\build\fto_tool.exe edge-pdb --max-depth 4 --out data\edge_d4.pdb --byte --gpu --validate
```

This produces `data\edge_d4.pdb.meta.txt` with the format, table size, visited
count, completed depth, CPU/CUDA engine, validation result when requested, and a
64-bit FNV-1a checksum of the raw table bytes. Use `--meta path` to choose a
different sidecar path, or `--no-meta` for temporary scratch runs.
