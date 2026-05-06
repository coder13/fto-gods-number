# Full FTO God's-Number Foundation Spec

Last updated: 2026-05-06.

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
candidate_10519963
proved no solution through depth 16
therefore verified lower bound >= 17
proof report: data/proofs/parallel_3050_bridge8_20260505_top01_lower17.jsonl
case file: tests/cases/parallel_3050_bridge8_20260505_top01_lower17.txt
```

The active search direction is bridge-aware GPU candidate generation followed
by threshold-gated deep verifier probes. The current 3050 campaign path uses:

```text
gpu-rank-beam
full edge PDB
all 8 center-bridge PDBs
unique 2-ply beam expansion
periodic depth-16/17 top-candidate probes
ntfy.sh proof milestone alerts
```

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
- [docs/artifacts.md](docs/artifacts.md): artifact layout, metadata, manifests,
  handoff expectations, and notable generated files.
- [docs/proof-strategy.md](docs/proof-strategy.md): long-term lower-bound and
  eventual coset/bucket upper-bound proof strategy.

## Near-Term Priorities

1. Let the current lower-bound GPU campaign run long enough to learn whether
   unique 2-ply beam expansion improves candidate quality.
2. Watch for a proof row with `proved_no_solution_through=17`, which would
   establish a verified lower bound of at least 18.
3. If candidate search finds many threshold-passing states but proof time
   dominates, optimize verifier throughput.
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
