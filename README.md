# Face-Turning Octahedron God's number

**Computer-assisted result, 30 December 2026.** Every position of regular
FTO can be solved in at most **32 outer face turns**, using interchangeable
same-colour centres and free rotations. The argument uses Arhan Chaudhary’s
[published 23-turn trapezoid result](https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0)
and an external computation. The exact diameter remains open.

Read the full report in [Markdown](upper/FTO-32.md) or [PDF](upper/FTO-32.pdf).

**[The road to 23](docs/road-to-23/)** follows the distance-23 search and
the attempt to solve every position in 23 turns. Try two scrambles that
cover 933,120 positions and [replay the A40 estimates](docs/road-to-23/evidence.md).
The four-month figure extrapolates from a selected batch. A complete
23-turn cover remains open.

See the [proof by cases](upper/STATUS.md), inspect the
[final census](upper/results/run32/reconcile-final.log), or
[replay the published evidence](upper/REPRODUCE.md#checking-the-final-32-turn-result).
[The Lean theorem](lean/Fto/Run32.lean) states the remaining hypotheses explicitly.

| Area | What lives here |
| --- | --- |
| [Lower bounds](lower/) | Candidate search, benchmarking, extraction and verification |
| [Upper bounds](upper/) | Chen projection, GPU terminal sets, two-sided coverage, solution certificates |
| [Lean proofs](lean/) | Move model, certificate replay, symmetry, selection and conditional bounds |
| [Shared engine](src/) | Native moves, coordinates, pruning tables, CPU and CUDA search |
| [Infrastructure](tools/) | Worker, facilitator, monitoring and artifact preparation |

The [research ledger](spec.md) records what has been checked. All previous
executable names are unchanged.

## Native foundation

The first milestone provides:

- geometric full FTO move tables for `R L U D F B BR BL` and inverses
- regular-center color state, not labeled pure-center state
- exact 12-edge even-permutation rank/unrank (`12! / 2`)
- vertex raw/canonical rank scaffolding with the expected canonical count of 960
- regular-center orbit rank/canonical helpers
- exact in-memory center-orbit PDBs, one per 12-center orbit
- exact in-memory simultaneous center-pair projection PDBs
- edge pattern database storage/generation code
- edge PDB sidecar metadata with checksums for generated artifacts
- an admissible IDA* scaffold using `max(edge, vertex, center)` projections
- proof-oriented solver controls for move ordering and expected-depth checks
- a batch verifier for reusable hard-position case files
- a deterministic random candidate finder for harder-state hunting
- a handoff manifest/checker for moving artifacts between GPUs
- a double-clickable worker client app, supporting CLIs, and test executable

Large generated tables belong in `data/` and should not be committed.

## Run The Worker App

There are two supported user paths:

- Release users download the binary bundle and open `fto_client_app`.
- Source users clone the repo, build once, then open the same app from `build/`.

The app opens a small local browser UI already pointed at
`http://165.227.205.143`. Press `Start Worker`, and leave the app running. The
app prepares missing local PDB
tables, asks the facilitator for verifier jobs, runs each claimed job, and
writes proof/log artifacts under `data/`. If the facilitator is temporarily
unavailable or has no jobs, the app keeps retrying once per minute.

## Build From Source

Windows:

```bat
make.bat
```

Linux:

```bash
chmod +x make.sh
./make.sh
```

Pass a CUDA architecture as the first argument when needed:

```bash
./make.sh 89
```

The default CUDA architecture is `native`. Use `86` for RTX 3050, `89` for
Ada/L4/L40S/4090, or `90` for H100/H200.

After building, open:

```text
build\fto_client_app.exe
```

on Windows, or:

```bash
./build/fto_client_app
```

on Linux.

## PDB Tables

Generated PDB tables are intentionally not tracked in git. A fresh clone starts
without `data/edge_full_3050.pdb` or the 8 `data/bridges/center_bridge_*.pdb`
files. The worker app runs `fto_prepare_pdbs` automatically before claiming
work. This may take a while on a new machine, but the generated tables are
reused on later runs.

## Quick Checks

```text
build/fto_tests
build/fto_tool info
build/fto_tool cuda-info
build/fto_verify_cases --cases tests/cases/shallow_cases.txt
build/fto_handoff_manifest --verify --out data/handoff_manifest.txt
```

The solver uses exact in-memory vertex and center-orbit PDBs by default.
Disable them when comparing search behavior:

```text
build/fto_tool solve --scramble "R U F" --max-depth 3 --no-vertex-pdb
build/fto_tool solve --scramble "R U F" --max-depth 3 --no-center-pdb
build/fto_tool solve --scramble "R U F" --max-depth 3 --no-center-pair-pdb
build/fto_tool solve --scramble "R U F" --max-depth 3 --no-move-ordering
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
Add `--proof-out data\proofs\run_name.jsonl` to save the same transcript as a
portable proof artifact. The report records the case file, command line,
enabled heuristic stack, edge PDB path/checksum when present, per-case proof
results, and the final pass/fail summary.

For deliberate deep lower-bound probes, add GPU prefix filtering and the
bounded GPU IDA suffix search:

```text
build/fto_verify_cases --cases tests/cases/candidate_lower18.txt --gpu-prefix-depth 5 --gpu-prefix-batch 262144 --gpu-recursive-ida --gpu-recursive-depth 12 --gpu-recursive-batch 262144 --jsonl --proof-out data/proofs/candidate_lower18.jsonl
```

The GPU prefix path generates a fixed-depth prefix frontier, scores edge plus
all loaded center-bridge projections on the GPU, combines those with the small
CPU projections, and sends only viable prefixes onward. With
`--gpu-recursive-ida`, the CPU still controls proof bookkeeping and high-level
splitting, but CUDA runs exact bounded DFS suffixes in batches, using the edge
PDB and all loaded center-bridge tables on-device for pruning. This keeps the
proof exact while letting CUDA remove and search large batches before the CPU
fallback path is needed.

By default, `fto_verify_cases` auto-loads `data\edge_full_3050.pdb` plus the 8
standard `data\bridges\center_bridge_*.pdb` files when they exist. Pass
`--edge-pdb`, repeated `--center-bridge-pdb`, or `--no-default-pdbs` to override
that convention.


## Distributed Verifier Facilitator

The facilitator is infrastructure for campaign operators, not the public worker
app. It can run on a small VM and lease verifier batches to many machines:

```bash
python3 tools/fto_distributed_facilitator.py --batch-start 0 --batch-end 999999 --port 8080
```

Or start both facilitator services (batch coordinator + monitor) in one command:

```bash
tools/start_facilitator_servers.sh --batch-start 0 --batch-end 999999 --facilitator-port 8080 --monitor-port 8765
```

This facilitator provides:

- worker heartbeats (`/api/workers/heartbeat`) with machine id, OS, GPU, current batch, and per-worker batch rate
- batch claiming (`/api/batches/claim`) so many verifier machines can pull disjoint batch ids
- batch completion (`/api/batches/complete`) with batch ownership checks
- overview telemetry (`/api/overview`) for active workers, worker-to-batch mapping, worker hardware, per-worker throughput, and aggregate batches/sec
- a built-in minimal monitor page at `/` for live campaign visibility

Workers normally connect through `fto_client_app`; it defaults to
`http://165.227.205.143`, sends heartbeats, claims jobs, runs the verifier with
the job details returned by the facilitator, and marks batches complete.

`fto_verify_cases` now supports case-level sharding directly:

```bash
./build/fto_verify_cases --cases tests/cases/known_hard_batch.txt --jsonl \
  --case-batch-count 64 --case-batch-index 17
```

This runs only cases where `case_index % 64 == 17`, so distributed workers can
share one common case file while proving disjoint subsets without overlap.

This keeps coordinator compute requirements tiny while allowing Linux/Windows GPU workers (primarily NVIDIA) to churn in parallel on distinct verifier batches.

## Release Bundles

Do not commit built binaries. Release bundles are generated from the build tree
and attached to GitHub Releases.

After a Release build, create a zip with:

```bash
cmake --build build --target package --config Release
```

The zip contains the worker UI and the helper executables it launches. Release
users should download that zip, extract it, and open `fto_client_app`. GitHub
release bundles are portable CPU builds; source builds keep CUDA enabled by
default for GPU workers.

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
Add `--candidates-out data\candidates\batch_name.jsonl` to save the complete
candidate batch as a portable artifact. Candidate reports record the command
line, sample parameters, enabled heuristic stack, optional edge PDB checksum,
kept states, proof results when requested, and verifier-ready case lines.
This is not yet a sophisticated hard-state search, but it gives us a repeatable
pipeline for random-scramble baselines and regression candidates.

Long candidate runs can write monitor-friendly progress logs:

```powershell
.\build\fto_find_candidates.exe --mode hill-climb --restarts 1500 --steps 250 --samples 376500 `
    --scramble-length 55 --keep 100 --seed 20260509 --edge-pdb data\edge_full_3050.pdb `
    --jsonl --progress-every 1000 --progress-log data\logs\hillclimb.log `
    --candidates-out data\candidates\hillclimb.jsonl
```

Use `fto_extract_cases` to turn saved candidate reports into verifier case
files:

```powershell
.\build\fto_extract_cases.exe --input data\candidates\batch_name.jsonl --out tests\cases\known_hard_batch_name.txt --kind lower
.\build\fto_verify_cases.exe --cases tests\cases\known_hard_batch_name.txt --jsonl --proof-out data\proofs\known_hard_batch_name.jsonl
```

`--kind lower` extracts lower-bound cases, `--kind exact` extracts exact-depth
cases, and `--kind both` extracts both while deduplicating identical case lines.
`tests\cases\known_hard_template.txt` is the landing pad for community hard
positions or generated candidates that should be tracked as named targets.

The center projection is two exact `369,600`-state byte tables. Each orbit has
diameter `8`, and the two orbit distances are combined with `max`, not `sum`.
Use `fto_tool center-pdb-info` to print the exact distance histogram for each
center-orbit projection and each center-pair projection.
The solver also builds 16 tiny simultaneous center-pair projections in memory:
one tracked color from center orbit 0 paired with one tracked color from center
orbit 1. Each pair projection has `48,400` states and diameter `6`. These tables
are also combined with `max`; they are meant to catch cross-orbit move-scheduling
pressure without approaching the full `136.6` billion-state regular center table.

The full edge PDB has `239,500,800` entries. Exact full tables should use byte
format because edge distances may exceed 15. The 4-bit format is still available
with `--nibble`, but it is only valid for shallow/debug tables through depth 15.

The center-bridge PDB pilot tracks one full center orbit plus one three-center
color mask from the other orbit. This is meant to test stronger center
heuristics without attempting the full regular-center coordinate:

```powershell
.\build\fto_center_bridge_pdb.exe --full-orbit 0 --mask-orbit 1 --mask-color 0 --out data\bridges\center_bridge_o0_m1_c0.pdb --gpu --progress --validate
.\build\fto_find_candidates.exe --mode hill-climb --restarts 100 --steps 100 --keep 20 --edge-pdb data\edge_full_3050.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c0.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c1.pdb --diversity edge-bridge --jsonl
.\build\fto_find_candidates.exe --mode center-bridge-frontier --samples 1000 --keep 100 --edge-pdb data\edge_full_3050.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c0.pdb --jsonl --candidates-out data\candidates\center_bridge_frontier.jsonl
```

Use `--diversity edge`, `--diversity center`, `--diversity bridge`,
`--diversity edge-center`, `--diversity edge-bridge`, or
`--diversity center-bridge` when a long search keeps returning too many
near-identical top candidates. Bridge diversity requires at least one
`--center-bridge-pdb`. Repeating `--center-bridge-pdb` loads multiple bridge
tables and combines them with `max(...)`; all loaded bridge projection ranks
are now used for bridge diversity signatures and recorded as
`center_bridge_ranks` in JSONL reports. The first bridge table is still used
for bridge frontier reconstruction and the legacy `center_bridge_rank` field.
Candidate ranking also records `center_bridge_distances` and
`center_bridge_pressure`, the sum of loaded bridge distances. Pressure is only
a tie-breaker among candidates with the same admissible lower bound; it is not
used as a proof heuristic.

Candidate search uses staged scoring by default: it scores cheaper projections
first and only touches the larger bridge stack when that state can still matter
for the kept set. For independent random sweeps, add `--gpu-score-batch N` to
keep the edge and bridge tables resident on the GPU and score table lookups in
batches. Hill-climb remains CPU-controlled and benefits from staged scoring;
with `--gpu-score-batch N`, hill-climb also sends each multi-neighbor step to
the GPU for edge plus bridge stack scoring. Hill-climb can use
`--neighbors-per-step N` to evaluate several one-move mutations from the current
scramble at each step and advance to the best neighbor. This spends more
evaluations per step but makes each local move less myopic; try `8`, `16`, or
`32` with `--gpu-score-batch N` for quality-focused candidate runs and scale
restarts/steps to keep the total evaluation budget under control. Center,
center-pair, and vertex scores are still computed on CPU because those
in-memory projections are small compared with the edge and bridge tables.

`--mode gpu-rank-walk` is the more GPU-native local search mode. It keeps the
current full state on CPU, appends candidate moves, and asks the GPU to mutate
the current edge rank plus all loaded center-bridge ranks directly before
scoring them. That avoids CPU edge/bridge reranking for every neighbor while
preserving the full-state scramble needed for verifier cases. The mode uses a
persistent GPU worker so CPU vertex, center, and center-pair scoring for the
neighbor batch can run while CUDA mutates and scores edge/bridge ranks:

```powershell
.\build\fto_find_candidates.exe --mode gpu-rank-walk --restarts 100 --steps 100 --neighbors-per-step 16 --gpu-score-batch 16 --keep 20 --edge-pdb data\edge_full_3050.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c0.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c1.pdb --diversity edge-bridge --jsonl
```

`--mode gpu-rank-beam` keeps many active rank walks alive at once and expands
all of them each step. This is the mode intended to keep the GPU busy without
using the card as if it were a headless compute device. The batch size per step
is `active_walks * neighbors_per_step`; for a desktop RTX 3050 that is also
driving monitors, start around `--active-walks 512 --neighbors-per-step 16`
and scale upward only if the machine stays responsive:

```powershell
.\build\fto_find_candidates.exe --mode gpu-rank-beam --active-walks 512 --restarts 512 --steps 100 --neighbors-per-step 16 --gpu-score-batch 1 --keep 100 --edge-pdb data\edge_full_3050.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c0.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c1.pdb --diversity edge-bridge --jsonl
```

Add `--gpu-progress` for live stderr lines, and always pair long runs with
`--progress-log path` so GPU handoffs are recorded without disturbing JSONL
candidate output. The log uses `candidate_gpu event=submit` when rank-mutation
work is handed to the GPU and `candidate_gpu event=done` when that batch has
finished, including `batch`, `gpu_window_ms`, `cpu_overlap_ms`, and
`cpu_wait_ms`. If batches are only a few milliseconds wide, increase
`--active-walks` or `--neighbors-per-step`; the goal is fewer, wider GPU windows
rather than many tiny bursts.

Use `--gpu-target-batch N` with beam mode when you want the finder to choose a
large enough effective neighbor count for the current active-walk population.
For example, `--active-walks 2048 --gpu-target-batch 1048576` expands each
active walk by 512 moves and sends about one million rank mutations to the GPU
per step. On the 3050 smoke with two bridge tables, that produced roughly a
0.2-second measured GPU worker window with no CPU wait; use all 8 bridge tables
and increase target batch gradually if you want wider windows. Stay below
Windows display-driver timeout territory on the monitor GPU; prefer multiple
sub-second to low-second batches over one very long kernel.

Add `--gpu-prefilter-factor N` to beam mode when the GPU batch is much wider
than the number of candidates the CPU should fully materialize. The GPU scores
edge plus all loaded center-bridge projections for the full batch, then the CPU
keeps only `active_walks * N` projection-strong survivors for full-state
vertex, center, center-pair, and reporting work. Start with `4` or `8` on the
3050. This is a throughput knob for million-candidate beam sweeps; because the
CPU must wait for GPU projection scores before choosing survivors, it trades
some CPU/GPU overlap for less CPU-side candidate construction.

Rank mutation scoring uses one fused CUDA path for edge plus all loaded
center-bridge projections, and the GPU worker reuses device buffers across beam
steps. That keeps long beam runs from paying device allocation cost for every
batch.

To compare candidate GPU scoring throughput across machines, use
`fto_benchmark_candidates`. It keeps the edge and bridge tables resident on the
GPU and times the scoring kernel used by random sweeps and GPU-batched
hill-climb neighbors. It also includes `edge_mutate_rank_score_gpu` and
`bridge_mutate_rank_score_gpu`, the same rank-mutation kernels used by
`--mode gpu-rank-walk`: the GPU applies one move to edge and center-bridge
projection ranks, reranks the child projections, and scores edge distance,
bridge distance, and bridge pressure. The benchmark also reports
`rank_walk_sync_gpu_then_cpu` and `rank_walk_async_cpu_gpu_overlap` so the
worker-thread overlap can be compared across neighbor batch sizes and GPUs:

```powershell
.\build\fto_benchmark_candidates.exe --edge-pdb data\edge_full_3050.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c0.pdb --center-bridge-pdb data\bridges\center_bridge_o0_m1_c1.pdb --states 4096 --batch 1024 --neighbor-batch 8 --iterations 20 --warmup 3 --scramble-length 30
```

For a more useful 3050-vs-4090 comparison, run with all 8 bridge PDBs and a
larger batch/iteration count, then save the output with the GPU model and driver
metadata from `fto_tool cuda-info`.

Edge PDB generation writes a sidecar metadata file by default:

```powershell
.\build\fto_tool.exe edge-pdb --max-depth 4 --out data\edge_d4.pdb --byte --gpu --validate
```

This produces `data\edge_d4.pdb.meta.txt` with the format, table size, visited
count, completed depth, per-depth BFS layer stats, CPU/CUDA engine, validation
result when requested, and a 64-bit FNV-1a checksum of the raw table bytes.
CUDA runs also record the GPU name, compute capability, memory size, SM count,
and related device properties. Use `--meta path` to choose a different sidecar
path, or `--no-meta` for temporary scratch runs.

Add `--progress` to print a line as each BFS depth completes. Add
`--progress-log data\logs\run_name.log` when using the web monitor so the live
log is durable even if the terminal scrollback disappears. For long runs that
resume from an existing deep checkpoint, use `--checkpoint-from-depth N` to skip
rewriting the full 240 MB checkpoint table at tiny early depths.

## Local Web Monitor

For long 3050 or rented-4090 runs, start the read-only LAN monitor from the repo
root with Python 3:

```powershell
python .\tools\fto_web_monitor.py --host 0.0.0.0 --port 8765
```

Then open `http://<machine-ip>:8765/` from another machine on the same trusted
local network. The monitor does not start, stop, delete, rewrite, or validate
solver artifacts. It only reads existing logs, checkpoint metadata, PDB sidecar
metadata, candidate/proof JSONL reports, and the handoff manifest.

Recommended long-run pattern:

```powershell
New-Item -ItemType Directory -Force data\logs
$log = "data\logs\edge_full_{0}.log" -f (Get-Date -Format yyyyMMdd_HHmmss)

.\build\fto_tool.exe edge-pdb --until-complete --out data\edge_full.pdb --byte --gpu --progress `
    --progress-log $log --validate --checkpoint-dir data\checkpoints\edge_full `
    --checkpoint-every-layer --checkpoint-from-depth 9
```

Keep using `--progress-log`, `--checkpoint-dir`, and `--checkpoint-every-layer`
so the monitor has live log output plus durable checkpoint progress if the
browser refreshes or the job is interrupted. If the machine is not on a trusted
private network, access the monitor through SSH tunneling or a VPN instead of
exposing the port publicly.

Long CUDA PDB jobs can checkpoint after each completed BFS layer:

```powershell
.\build\fto_tool.exe edge-pdb --max-depth 20 --out data\edge_full.pdb --byte --gpu --progress --validate `
    --checkpoint-dir data\checkpoints\edge_full --checkpoint-every-layer
```

To prove resume behavior before a long run, stop shallow and then resume:

```powershell
.\build\fto_tool.exe edge-pdb --max-depth 3 --stop-after-depth 1 --out data\edge_resume_smoke.pdb --byte --gpu --progress --validate `
    --checkpoint-dir data\checkpoints\edge_resume_smoke --checkpoint-every-layer

.\build\fto_tool.exe edge-pdb --max-depth 3 --out data\edge_resume_smoke.pdb --byte --gpu --progress --validate `
    --checkpoint-dir data\checkpoints\edge_resume_smoke --checkpoint-every-layer --resume
```

Checkpoint directories contain `edge_table.pdb`, `frontier.bin`, and
`checkpoint.meta.txt`. Resume validates the saved table and frontier checksums
before continuing. Use `fto_tool pdb-info --edge-pdb data\edge_resume_smoke.pdb`
to inspect a table checksum without running a search.

## 3050 To 4090 Handoff

The intended workflow is:

1. On the RTX 3050, build and run the full test suite.
2. Generate shallow/pilot PDBs, candidate batches, and verifier case files.
3. Keep every `.pdb` with its `.meta.txt` sidecar.
4. Before copying, generate a manifest:

```powershell
.\build\fto_handoff_manifest.exe --verify --out data\handoff_manifest.txt
```

5. Copy the project, `tests\cases\*.txt`, selected `data\*.pdb*` and
   `data\bridges\*.pdb*` artifacts, selected `data\checkpoints\...`
   directories, selected `data\proofs\...` reports, selected
   `data\candidates\...` reports, and
   `data\handoff_manifest.txt` to the rented 4090 machine.
6. On the 4090, run:

```powershell
.\build\fto_tool.exe cuda-info
.\build\fto_handoff_manifest.exe --verify
.\build\fto_tool.exe edge-pdb --max-depth 4 --out data\edge_4090_smoke.pdb --byte --gpu --validate --progress
```

The smoke table proves CUDA, move tables, validation, metadata, and checksum
generation all work before starting a long run. Compare the 3050 and 4090
metadata sidecars to confirm which machine produced each table.

`fto_handoff_manifest` scans `data\*.pdb`, `data\bridges\*.pdb`,
`data\checkpoints\*\checkpoint.meta.txt`, `data\proofs\*.txt`,
`data\proofs\*.jsonl`, `data\candidates\*.txt`, `data\candidates\*.jsonl`, and
`tests\cases\*.txt`. With `--verify`, it streams table, checkpoint, proof,
candidate, and case files and checks them against checksums without loading
whole PDBs into RAM. Center-bridge PDBs are expected to have validation-passing
metadata sidecars. Add `--jsonl` if you want a machine-readable manifest.
