# Artifacts And Handoff

Generated artifacts should be reproducible and checksum-addressable.

## Layout

Important generated paths:

```text
data/*.pdb
data/*.pdb.meta.txt
data/bridges/*.pdb
data/bridges/*.pdb.meta.txt
data/checkpoints/*/checkpoint.meta.txt
data/checkpoints/*/edge_table.pdb
data/checkpoints/*/frontier.bin
data/candidates/*.jsonl
data/proofs/*.jsonl
tests/cases/*.txt
data/handoff_manifest.txt
data/logs/*
```

Large generated tables should stay out of git.

## Metadata Expectations

Every generated table should answer:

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

Proof and candidate reports should include enough state signature and heuristic
data to reproduce or audit why a case was selected.

## Handoff Manifest

Use:

```powershell
.\build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
```

The manifest/checker verifies artifacts before handoff to another machine
without requiring every consumer to remember individual checksums.

## Notable Current Artifacts

```text
data/edge_full_3050.pdb
checksum: 0x3c52bc8c32e0c5c1
format: byte
max edge distance: 13

data/bridges/center_bridge_*.pdb
count: 8
depth: 9
status: CUDA-generated and validated

data/proofs/parallel_3050_bridge8_20260505_top01_lower17.jsonl
meaning: candidate_10519963 proved no solution through depth 16

data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl
meaning: proved no solution through depth 20, certifying lower bound >= 21
nodes: 31,500,033,706,264
time: 177,026,470 ms, about 49.2h on RTX 3050
case: tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
```

## 3050-To-4090 Handoff Shape

```text
1. Generate or resume PDBs on the 3050.
2. Save sidecars and checkpoints.
3. Run candidate searches and save reports.
4. Extract promising candidates into verifier case files.
5. Run verification and save proof reports.
6. Generate a handoff manifest with checksums.
7. Copy selected artifacts to the 4090.
8. Re-run manifest verification before heavy computation.
```
