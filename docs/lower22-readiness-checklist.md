# Lower 22 Readiness Checklist

Use this checklist before starting any run intended to prove a candidate has no
solution through depth 21, which would certify a lower bound of at least 22.

Lower 22 is not just "one more depth" after lower 21. It changes the run from a
long proof into a much more expensive proof where a bad setting can waste days.
Do not start the long run until the items below have explicit evidence.

## 1. Lower 21 Is Durable

- [x] The lower 21 proof completed successfully.

  Evidence to collect:

  ```text
  proof row status=ok
  proved_no_solution_through=20
  certified lower bound = 21
  ```

- [x] The proof JSONL exists and has a final successful row.

  Current artifact:

  ```text
  data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl
  ```

- [x] The matching case file exists.

  Current artifact:

  ```text
  tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt
  ```

- [x] The branch ledger and checkpoint files are preserved beside the proof.

  These are useful for audit and for understanding the branch distribution even
  after the proof is complete.

  Expected artifact shape:

  ```text
  data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl.branches.jsonl
  data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl.checkpoint.jsonl
  data/proofs/lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl.metrics.jsonl
  ```

- [x] A handoff or checksum manifest covers the proof, case file, PDBs, and
  bridge tables used by the proof.

  This protects against accidentally proving lower 22 against a different set
  of artifacts.

  Verified on 2026-05-19:

  ```text
  .\build\fto_handoff_manifest.exe --root . --verify --out data\handoff_manifest.txt
  artifact_count=1012
  warnings=0
  failed=0
  ```

## 2. Candidate Identity Is Unambiguous

- [x] The candidate used for lower 22 is exactly the same candidate that passed
  lower 21.

  Check that the case name, candidate name, scramble/state encoding, and source
  candidate JSONL agree.

- [x] The lower 22 case file asks for the next proof target only.

  For lower 22, the verifier should prove:

  ```text
  no solution through depth 21
  therefore lower bound >= 22
  ```

  Current local case file:

  ```text
  tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt
  ```

- [x] The command does not accidentally restart an easier target.

  Watch especially for stale values like:

  ```text
  --start-depth 20
  --assume-no-solution-through 19
  ```

  For lower 22, the active depth should be 21 and the assumed prior proof should
  be no solution through 20.

  Verified on 2026-05-19 with bounded lower22 samples:

  ```text
  --start-depth 21
  --assume-no-solution-through 20
  max_depth=21
  expect_no_solution_through=21
  ```

## 3. Verifier Mode Is The Proven Fast Path

- [x] The default long-run verifier path is the stable legacy GPU suffix path
  unless a newer mode has beaten it in controlled benchmarks.

  The full GPU projection child-pruning path reduced counted nodes, but remains
  slower on the current lower22-shaped benchmarks because each child is more
  expensive to score. On a four-survivor sample, legacy prefix 5 / recursive 12
  with automatic checkpoint cadence finished in about 64.2s wall / 51.7s case
  time. Full projection with child pruning finished in about 78.0s wall / 65.5s
  case time despite pruning about 92% of evaluated children. Full projection
  without child pruning was worse, about 84.0s wall / 70.9s case time.

- [x] If using the legacy path, the command explicitly includes:

  ```text
  --gpu-legacy-heuristic
  ```

- [x] If testing any newer pruning mode, it is behind an explicit flag and not
  silently enabled for the production lower 22 run.

- [x] The startup logs confirm the intended GPU mode.

  Look for startup lines such as:

  ```text
  verifier_start
  verifier_pdbs
  verifier_gpu
  verifier_case_start
  ```

  Confirm the active depth, recursive GPU depth, prefix depth, PDB paths, and
  resume/checkpoint paths before walking away.

  Verified bounded samples printed `verifier_start`, `verifier_pdbs`,
  `verifier_gpu`, and `verifier_case_start` with the intended lower22 settings.

## 4. Prefix Depth Has Been Benchmarked For Lower 22

- [x] `--gpu-prefix-depth 4` has been tested on a bounded lower 22 sample.

- [x] `--gpu-prefix-depth 5` has been tested on the same bounded sample.

- [x] `--gpu-prefix-depth 6` has been tested if branch variance or scheduling
  overhead is unclear.

- [x] The comparison uses equivalent work, not raw branches/sec alone.

  A branch at prefix depth 4 is much larger than a branch at prefix depth 5.
  A branch at prefix depth 6 is much smaller. Compare using:

  ```text
  wall time over equivalent prefix space
  total nodes/sec
  completed survivor ranges
  GPU queue wait
  branch time variance
  checkpoint interval and lost-work risk
  ```

- [x] The selected prefix depth has a written reason.

  Example:

  ```text
  prefix depth 5 chosen because it preserves restart granularity while keeping
  branch scheduling overhead below observed GPU-search time
  ```

  Current one-survivor lower22-shaped results:

  ```text
  prefix 4 / recursive 12: about 149s case time, too much work per survivor
  prefix 5 / recursive 12: about 17.5s case time, best sampled legacy setting
  prefix 6 / recursive 12: about 52s case time, prefix scoring dominates
  ```

  Current four-survivor prefix-5 results:

  ```text
  prefix 5 / recursive 12 / legacy / checkpoint auto: 64.2s wall, 51.7s case
  prefix 5 / recursive 12 / legacy / checkpoint every survivor: 68.2s wall, 55.7s case
  prefix 5 / recursive 12 / full projection + child pruning: 78.0s wall, 65.5s case
  prefix 5 / recursive 12 / full projection no child pruning: 84.0s wall, 70.9s case
  ```

## 5. GPU Recursive Depth Has Been Benchmarked

- [x] The current known-good recursive depth has been tested on lower 22-shaped
  work.

  The 3050 default has often been `--gpu-recursive-depth 12`, but lower 22 may
  shift the best point.

- [x] At least one shallower and one deeper setting were tested if time allows.

  Suggested bounded tests:

  ```text
  --gpu-recursive-depth 11
  --gpu-recursive-depth 12
  --gpu-recursive-depth 13
  ```

- [x] The selected depth keeps batches large enough without making register
  pressure or local-memory spills dominate.

- [x] The benchmark records:

  ```text
  wall time
  nodes/sec
  GPU nodes/sec
  GPU node percent
  GPU batches
  GPU leaves
  GPU queue wait
  completed survivor count
  ```

  Current one-survivor prefix-5 legacy results:

  ```text
  recursive 11: about 20.7s case time
  recursive 12: about 17.5s case time
  recursive 13: about 29.2s case time
  ```

  Current four-survivor legacy comparison:

  ```text
  recursive 10: about 115.4s wall, 102.9s case, 48 GPU batches
  recursive 12: about 64.2s wall, 51.7s case, 1 GPU batch with auto checkpointing
  ```

## 6. Branch Checkpointing Is Acceptable

- [x] The branch ledger is enabled.

  Expected flag:

  ```text
  --branch-ledger-out <path>
  ```

  Or verify that the default sidecar path is being created.

- [x] Checkpoint writes are enabled and updating.

  Expected artifact:

  ```text
  <proof-out>.checkpoint.jsonl
  ```

- [x] Restart behavior has been smoke-tested on a small case or bounded run.

  The verifier should skip completed survivor ranges and resume from the next
  incomplete range.

  Verified on 2026-05-19: a bounded run advanced from 1/449,280 to
  2/449,280 survivors using the same checkpoint. Changing prefix depth reset
  active survivor resume to 0/0 instead of reusing incompatible survivor ranges.

- [x] The expected lost work from a desktop restart is acceptable.

  Prefix depth 4 may have better raw throughput but can lose more in-progress
  work if a single branch runs for a long time. The current production choice
  is prefix depth 5 with automatic checkpoint cadence. Do not use
  `--checkpoint-survivors 1` for the real lower22 proof; it is useful for
  resume smoke tests but slowed the four-survivor sample.

## 7. Branch Variance Is Understood

- [ ] Lower 21 branch timing data has been reviewed.

  Useful questions:

  ```text
  Are most branches similar?
  Are there rare branches that are many times slower?
  Does throughput fall late in the proof?
  ```

- [ ] Lower 22 bounded benchmarks include enough branches to catch variance.

  A tiny sample can lie. We now have one-survivor and four-survivor samples,
  enough to choose the obvious stable settings and reject the slower pruning
  variants. Prefer at least hundreds of completed branches for final variance
  modeling, and more if branch times are noisy.

- [ ] The web monitor or metrics file can show whether a run is slow because of
  hard branches or because the process is stuck.

## 8. PDB And Projection Inputs Are Known

- [ ] The edge PDB path is known and matches the lower 21 proof input.

  Common default:

  ```text
  data/edge_full_3050.pdb
  ```

- [ ] The 8 center-bridge PDB paths are known and match the lower 21 proof
  input.

- [ ] Vertex, center-orbit, and center-pair PDB defaults are either intentionally
  enabled or intentionally disabled.

- [ ] If using default PDB loading, startup logs confirm exactly which defaults
  were loaded.

- [ ] If overriding PDB paths, the command records every override explicitly and
  the manifest/checksum output captures those files.

## 9. Proof Semantics Are Correct

- [ ] The verifier is proving absence of solutions through depth 21, not merely
  searching for a solution at depth 21.

- [ ] The case kind is lower-bound/no-solution-through, not exact-depth.

- [ ] The verifier combines projection heuristics with `max`, not `sum`.

- [ ] Commutation and same-face pruning are enabled only in ways already covered
  by correctness tests.

- [ ] If any pruning changes are enabled, they have passed shallow CPU/GPU
  agreement tests.

## 10. Notifications Are Wired For The Right Milestone

- [ ] ntfy topic is configured.

  Current topic:

  ```text
  cailyn-sinclair-notifications
  ```

- [ ] The threshold includes the lower 22 milestone.

  For a lower 22 proof, notify when the verifier proves no solution through 21
  and certifies lower bound 22.

- [ ] A test notification has recently succeeded, or the last known successful
  notification is recent enough to trust.

- [ ] The web monitor and console output both show the certified lower bound
  separately from candidate heuristic values.

## 11. Web Monitor Can Tell The Right Story

- [ ] The monitor shows the active verifier job and how long it has been
  running.

- [ ] The monitor shows:

  ```text
  active depth
  completed survivor branches
  total survivor branches
  remaining survivor branches
  survivor percent
  branches/sec
  nodes/sec
  GPU nodes/sec
  latest metric timestamp
  proof/case name
  ```

- [ ] The monitor distinguishes candidate search, probing, and verification.

- [ ] The monitor can show whether the current run is using legacy GPU heuristic
  mode or full projection pruning mode.

- [ ] Stale metrics are obvious.

  The page should not look healthy if the process is running but proof metrics
  have not updated for longer than expected.

## 12. Resource And Stability Checks

- [ ] Disk space is sufficient for proof, metrics, branch ledger, logs, and
  handoff manifests.

- [ ] The machine power/sleep settings will not suspend the run.

- [ ] The GPU is not also being used for a competing heavy workload.

- [ ] Windows updates/restarts are paused or understood.

- [ ] Console scrollback or log output is enough to see startup lines and recent
  errors.

- [ ] Any previous failed run artifacts are either archived or clearly separated
  by run name.

## 13. Command Is Captured Before Launch

- [ ] The exact verifier command or facilitator job configuration is saved in notes or a run log before launch.

- [ ] The command includes:

  ```text
  --cases <lower22 case file>
  --proof-out <lower22 proof path>
  --jsonl
  --gpu-prefix-depth <benchmarked value>
  --gpu-recursive-ida
  --gpu-recursive-depth <benchmarked value>
  --gpu-recursive-batch <benchmarked value>
  --start-depth 21
  --assume-no-solution-through 20
  --gpu-legacy-heuristic unless a newer mode is benchmark-approved
  ```

- [ ] The run name/path makes the target clear.

  Prefer names that include:

  ```text
  candidate id
  top rank
  lower22
  date or run id
  ```

## 14. Stop Conditions Are Clear

- [ ] Stop immediately if a solution is found at depth 21.

  That means this candidate does not certify lower bound 22.

- [ ] Stop and investigate if the process exits nonzero.

- [ ] Stop and investigate if metrics stop updating for more than the agreed
  watch interval while the process appears idle.

- [ ] Stop and investigate if branch/sec collapses far below benchmarked
  expectations for multiple consecutive metric windows.

- [ ] Continue if branch/sec varies but nodes/sec and branch completion continue
  within expected variance.

## 15. Post-Run Requirements

- [ ] If lower 22 succeeds, preserve the final proof artifacts before starting
  another experiment.

- [ ] Generate or update a manifest/checksum report.

- [ ] Update project documentation with:

  ```text
  candidate name
  proof target
  command
  runtime
  nodes searched
  prefix depth
  recursive depth
  GPU mode
  result
  artifact paths
  ```

- [ ] Push documentation and source changes only after generated large data files
  are confirmed to remain out of git.

## Recommended Launch Policy

Do not launch the full lower 22 proof until these are true:

```text
lower21 proof is complete and checksummed
lower22 case file is derived from exactly that candidate
prefix depth 4 vs 5 has been benchmarked on lower22-shaped work
legacy GPU heuristic remains the production baseline unless beaten
branch ledger and checkpoint resume are confirmed
ntfy and web monitor both show the lower22 target correctly
the exact command is saved before launch
```

The default bias should be caution: start from the stable lower 21 verifier
configuration, benchmark only the dimensions likely to matter, and change one
production setting at a time.
