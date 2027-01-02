# Agent notes for regular FTO

Read the [research guide](docs/research/README.md), [experiment register](docs/research/experiments.md) and [open problems](docs/research/open.md) first. Use the [catalogue](docs/research/catalogue.md) to find prior approaches. The [ledger](spec.md) includes historical entries that may have been superseded.

## Working agreement

- Preserve the regular metric, the 12 solved frames and the distinction between fixed-frame counts and symmetry orbits. The current computer-assisted interval is 23–32.
- Before starting an experiment, specify the population, maximum moves, baseline, allowed route and deciding test. Look for existing receipts. Reuse [read-only checks](docs/research/verify.md) before launching new work.
- Report separate counts for supplied words, distinct full states, overlap and uncovered states. Label finite native computations, conditional Lean implications, selected samples and universal claims explicitly.
- Keep generated tables under `data/`. See [local data](docs/research/data.md) before staging ledgers. Use [native](native/README.md) for shared code and [worker instructions](docs/worker.md) for operational commands. Preserve separate work by other researchers.
- Put a new result next to its evidence. Update the register, open problems and ledger when it changes a decision. Stage the new reports, run `python3 docs/research/catalogue.py` and check with `python3 docs/research/catalogue.py --check`.

## Native solver background

The right long-term approach is not to brute-force the full FTO state space.
Regular FTO has about:

```text
31,408,133,379,194,880,000,000 states
```

That full state space is too large to store or enumerate naively. The intended
strategy is closer to the 2010 Rubik's Cube proof: build a reliable optimal
solver first, then build a proof system that checks huge buckets of states.
The Cube20 proof partitioned the cube into cosets, reduced them by symmetry,
and proved that every state in each reduced bucket was within the target bound.

References:

- Cube20: https://www.cube20.org/
- Jaap's FTO count and background: https://www.jaapsch.net/puzzles/octaface.htm
- Public FTO hard-position discussion: https://www.speedsolving.com/threads/some-hard-positions-for-face-turning-octahedron-puzzle.95216/

## Native components

The repo currently implements solver foundations and proof artifacts, not a
full coset upper-bound proof.

Implemented pieces include:

- Geometric move-table generation for the 16 regular FTO face turns:
  `R L U D F B BR BL` plus inverses.
- Regular-center color state. Same-colored centers are treated as identical;
  this project should not drift into pure/labeled-center FTO unless explicitly
  scoped.
- Edge rank/unrank for the even permutation coordinate with `12! / 2 =
  239,500,800` states.
- Vertex raw and canonical rank scaffolding. The canonical vertex count is
  expected to be `960`.
- Regular center orbit ranking for two 12-slot center orbits. Each orbit has
  `369,600` states.
- In-memory vertex and center pattern databases.
- In-memory center-pair projection databases. These track one color from center
  orbit 0 paired with one color from center orbit 1. There are 16 projections;
  each has `48,400` states.
- Edge PDB generation and storage, including byte and nibble formats.
- CUDA edge PDB generation, checkpointing, resume support, validation, metadata,
  checksums, and GPU device recording.
- IDA* optimal-search scaffold with admissible heuristics combined by `max`.
- Batch verification for expected exact-depth or no-solution-through-depth
  cases.
- Candidate search for random/harder-state hunting.
- Handoff manifests for moving artifacts between machines.

## Limits of the original solver

Do not describe the project as already proving regular FTO God's number.

The original fixed-goal CLI alone does not provide these results:

- A full regular FTO upper-bound proof.
- A real coset or bucket partition of the full state space.
- Symmetry-reduced coset enumeration.
- Full regular center PDB storage for all `136,604,160,000` center states.
- Optimal solutions for every full FTO state.

## Important Concepts

Projection means taking only part of the state and ignoring the rest. The
current solver uses projections for lower bounds:

```text
edge projection
vertex projection
center orbit projection
center pair projection
```

These are not cosets. They are smaller state views used to build admissible
heuristics.

Cosets or buckets are a future proof-system layer. A future proof would likely
partition the full state space by combinations of edge coordinate, center
projection, vertex coordinate, symmetry class, inverse symmetry, and
regular-center canonical form.

## Heuristic Rule

The heuristic stack should be combined with `max`, not `sum`, unless there is a
formal cost-partitioning proof.

Correct default:

```text
h(state) = max(h_edge, h_vertex, h_center, h_center_pair, ...)
```

Reason: one move can improve multiple projections at the same time. Summing
independent-looking projection distances can overestimate and break optimality.

## Coordinate And State Rules

The search engine should move toward packed integer coordinates. Sticker or
geometric models are useful for testing, but the scalable solver should operate
on ranked coordinates.

Regular FTO center rule:

```text
same-colored centers are identical
```

Avoid accidentally solving labeled-center/pure FTO. Center rank/canonicalization
must quotient the three identical centers of each color.

## Required Invariants

Preserve and extend tests for these invariants:

```text
move^3 = identity
move followed by inverse = identity
random scramble + inverse scramble = solved
Baby FTO state count = 138,240
Baby FTO diameter = 10
edge coordinate count = 239,500,800
edge rank/unrank round trips
vertex rank/unrank round trips
regular center rank/unrank round trips
PDB validation passes for generated depths
checkpoint resume matches uninterrupted generation
IDA* returns an optimal depth when it finds a solution
```

## GPU Guidance

Use the GPU for bulk parallel work:

```text
bulk BFS for PDBs
frontier expansion
batch move application
parallel checking of many states
atomic visited marking for BFS tables
```

Avoid using the GPU for naive deep recursive IDA* or full-state graph storage.
The CPU should control recursion, table loading, verification, and proof
bookkeeping. The GPU should expand frontiers and generate/check large batches.

## Proof Artifacts

When producing data for verification or handoff, prefer reproducible artifacts:

- `.pdb` table files.
- `.pdb.meta.txt` sidecar metadata.
- Checkpoint directories with table, frontier, and checkpoint metadata.
- Candidate JSONL/text reports.
- Proof JSONL/text reports.
- Extracted verifier case files from candidate reports.
- Handoff manifests with checksums.

Every generated table should have enough metadata to answer:

```text
what command produced it?
which format was used?
how many states were visited?
what depth was completed?
which engine generated it, CPU or CUDA?
which GPU generated it, if applicable?
what checksum identifies it?
was validation run?
```

## Historical workflow on two GPUs

The 3050-to-4090 workflow used these steps:

```text
1. Generate or resume PDBs on the 3050.
2. Save PDB sidecars and checkpoint directories.
3. Run candidate searches and save candidate reports.
4. Extract promising candidates into verifier case files.
5. Run verification and save proof reports.
6. Generate a handoff manifest with checksums.
7. Copy selected artifacts to the 4090.
8. Re-run manifest verification before heavy computation.
```

The current CLI pipeline is:

```powershell
.\build\fto_find_candidates.exe --samples 5000 --scramble-length 35 --keep 10 --jsonl --candidates-out data\candidates\batch.jsonl
.\build\fto_extract_cases.exe --input data\candidates\batch.jsonl --out tests\cases\known_hard_batch.txt --kind lower
.\build\fto_verify_cases.exe --cases tests\cases\known_hard_batch.txt --jsonl --proof-out data\proofs\known_hard_batch.jsonl
.\build\fto_handoff_manifest.exe --verify --out data\handoff_manifest.txt
```

Prefer this pipeline over ad hoc copy/paste when turning generated candidates
into tracked verification targets.

## Progress Tracking

Use `spec.md` as the living project tracker. When a phase is completed, update:

```text
Progress Ledger
Completed
In Progress
Next
Acceptance Checks
```

Do this even for small phases. The project is researchy enough that a stale
mental model becomes expensive quickly.

## Original milestones

For status see the register above. The original plan was:

```text
Milestone 1: full FTO state model works
Milestone 2: edge coordinate has 239,500,800 states
Milestone 3: edge PDB generated and saved
Milestone 4: IDA* solves random FTO states optimally at shallow depths
Milestone 5: verify a known 21-move edge-only hard state
Milestone 6: add and improve center PDBs
Milestone 7: verify a known 23-move regular FTO state
Milestone 8: search for 24-move regular FTO states
Milestone 9: design the coset/bucket proof for a global upper bound
```

## Coding Guidance

- For this repository, push completed changes directly to `main` unless the
  user explicitly asks for a feature branch or pull request. Do not spend time
  trying to open a GitHub PR as the default handoff path.
- Keep generated tables out of git. Large artifacts belong in `data/`.
- Keep proof and candidate outputs reproducible and checksum-addressable.
- Prefer small, exact projection tables before attempting huge tables.
- Keep CLI output scriptable. JSONL modes are useful for long runs.
- Do not remove or weaken validation to make a long run easier.
- Be precise in terminology: "projection" is implemented now; "coset proof" is
  future work unless explicitly added.
- Update `spec.md` after each completed phase so the next agent can resume
  without reconstructing the whole thread from diffs.
