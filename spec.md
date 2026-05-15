# Full FTO God's-Number Foundation Spec

Last updated: 2026-05-12.

This repository is a native C++17/CUDA research workbench for regular
Face-Turning Octahedron (FTO) God's-number work. It is not a completed
God's-number proof.

The current purpose is to build trustworthy machinery:

```text
coordinate engine
move tables
rank/unrank functions
projection pattern databases
optimal verifier
candidate search
portable proof and handoff artifacts
```

## Current Status

The solver foundation is working. The strongest durable result so far is:

```text
lower_bound_gpu_beam_3050_20260505_183244_top01_lower18
proved no solution through depth 17
therefore verified lower bound >= 18
proof report: data/benchmarks/comm_prune_lower18_rd10_gpu-recursive_iter01.proof.jsonl
case file: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower18.txt
```

The active search direction is bridge-aware GPU candidate generation followed
by threshold-gated deep verifier probes. The current 3050 campaign path uses:

```text
gpu-rank-beam
full edge PDB
all 8 center-bridge PDBs
unique 2-ply beam expansion
orbit conflict candidate scoring
edge-neutral stabilizer macro mining
optional macro mutation in candidate search
periodic depth-16/17 top-candidate probes
ntfy.sh proof milestone alerts
web monitor campaign/probe/certified-progress summary
```

Verifier throughput work has started. IDA* now reuses child heuristic values
computed during move ordering, prunes ordered children before recursive entry
when a bounded admissible heuristic already exceeds the remaining depth, and
lets GPU-prefix verification skip CPU projection scoring for prefixes already
rejected by GPU edge/bridge scores. GPU-recursive verification also keeps
prefix survivors as compact references instead of rebuilding heap-backed prefix
move vectors at every depth. The verifier also canonicalizes adjacent commuting
opposite-face turns (`R/BL`, `L/BR`, `U/D`, `F/B`) by keeping one face-ordering,
and the 3050 GPU-recursive default depth is now 10 after benchmark tuning.
For repeated deep probes of the same scramble, `fto_verify_cases` supports
`--start-depth N --assume-no-solution-through N-1` so a depth-20 attempt can
rely on an existing proof through depth 18 instead of rerunning it.
It also writes an automatic sidecar verifier checkpoint when `--proof-out` is
set. The default checkpoint path is `<proof-out>.checkpoint.jsonl`; after each
fully completed no-solution depth, the checkpoint records the completed depth
and node counts. During GPU-recursive verification it also records completed
survivor-prefix chunks within the current depth, guarded by prefix depth and
survivor count so changed verifier knobs do not skip mismatched branch sets. If
the desktop restarts before the final proof report is written, rerunning the
same verifier command resumes from the checkpoint unless
`--no-resume-checkpoint` is supplied.

Verifier benchmarking is available through `tools\benchmark_verify.ps1`. Use it
before and after verifier changes to compare `cpu`, `gpu-prefix`, and
`gpu-recursive` profiles on the same case file. The first smoke baseline is
recorded in `docs/progress.md`; it proves the benchmark harness and GPU
recursive path are working. The 2026-05-11 lower-bound benchmarks in
`docs/progress.md` are the current serious 3050 baseline: use
`-GpuPrefixDepth 5 -GpuRecursiveDepth 10 -GpuRecursiveBatch 262144` for depth
16/17/18 verifier probes unless a fresh benchmark says otherwise.

## Essential Rules

- Regular centers are identical by color. Do not drift into labeled-center FTO
  unless explicitly scoped.
- Projection heuristics combine with `max(...)`, not `sum(...)`, unless there
  is a formal cost-partitioning proof.
- Generated tables, proofs, candidates, checkpoints, and logs belong under
  `data/` or generated case paths, not as hand-maintained source.
- The project is currently proving lower bounds for individual candidates, not
  a global God's-number upper bound.

## Doc Map

- [docs/architecture.md](docs/architecture.md): state model, moves,
  coordinates, PDBs, IDA*, and GPU/CPU responsibilities.
- [docs/progress.md](docs/progress.md): compact progress ledger, verified
  results, active work, and blocked milestones.
- [docs/workflows.md](docs/workflows.md): build/test commands, monitor command,
  candidate/proof pipeline, and current 3050 campaign command.
- [docs/gpu-candidate-search.md](docs/gpu-candidate-search.md): current GPU
  candidate search design, beam modes, probe gating, and performance signals.
- [docs/orbit-based-strategy.md](docs/orbit-based-strategy.md): practical
  orbit-coordinate ideas for stronger candidates, macros, phases, and future
  bucket proofs.
- [docs/artifacts.md](docs/artifacts.md): artifact layout, metadata, manifests,
  handoff expectations, and notable generated files.
- [docs/proof-strategy.md](docs/proof-strategy.md): long-term lower-bound and
  eventual coset/bucket upper-bound proof strategy.
- [docs/fto-case-verification-strategy.md](docs/fto-case-verification-strategy.md):
  current individual-case verifier design, checkpoint/resume model, GPU split,
  bottlenecks, and improvement questions.

## Near-Term Priorities

1. Let the current lower-bound GPU campaign run long enough to learn whether
   unique 2-ply beam expansion improves candidate quality.
2. Watch the web monitor's certified-progress panel for
   `proved_no_solution_through=17`, which would establish a verified lower
   bound of at least 18.
3. If candidate search finds many threshold-passing states but proof time
   dominates, continue verifier throughput work. The next candidate is a
   projection MITM filter for deep probes.
4. If candidate quality stalls, build stronger projections/PDBs instead of
   only increasing GPU throughput.

## Acceptance Checks

Use these after implementation changes:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
.\build\fto_tests.exe
.\build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
```

For script-only changes, also parse touched PowerShell scripts with:

```powershell
$tokens=$null; $errors=$null; [System.Management.Automation.Language.Parser]::ParseFile('.\tools\script.ps1', [ref]$tokens, [ref]$errors) | Out-Null; if ($errors.Count -gt 0) { $errors | Format-List; exit 1 }
```
