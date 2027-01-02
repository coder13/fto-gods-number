# Boundary B decision

The six cases come from the overnight review's B controls. In each of the
two groups, the three targets have the same noncorner body after
normalization. Each has 48 normalized orientations, and the body sets
coincide. `shared.py` checks this before writing the native candidate.
The source cases and alignment record are copied into `cases/`.

The existing-bank screen found no ≤21 witness in 952,865 rows of the
specified inventories, after all paired actions. This is a scoped lookup,
not an exclusion. The shared native fork uses the original lifted 10+11
join. It shares the edge graph, ball and right probes across the three
targets. Each target retains its own corner key and witness. A complete
exclusion requires every edge bucket and the independent arrival masses
for that target. A positive answer is replayed in the native and sticker
models. The fixed-side 2+21 premise remains unproved even if all six
targets have positive answers.

`preflight.json` records the bounded tests. The planted control recovers
the known boundary1 witness three times. The distinct-target replay checks
the full site transform in one bucket. The 64-bucket samples do not prove
absence. Their timings suggest roughly six hours for both groups if
linear scaling holds, excluding some overhead. The driver has a combined
six-hour wall cap and stops searching a target after a verified witness.
No paid compute is used.

From the repository root, with a model file matching the pinned digest

```sh
d=lower/h200/center-fibers-audit/boundary-b
python3 -B "$d/shared.py" run 03 /tmp/fto-b-sample --model /path/to/model \
  --first 0 --count 64 --stride 6500 --threads 8 --seconds 240
python3 -B "$d/driver.py" --out "$d/decision" --scratch /tmp/fto-b-work \
  --model /path/to/model
python3 -B "$d/audit.py" "$d/decision"
```

The driver checkpoints 16 disjoint shards per group, alternating groups.
The journal accounts for elapsed attempts. A missing end record requires
manual reconciliation before resuming. A partial run or cap is unknown.
The archived compressed bucket receipts can be audited without the
temporary binaries. The native search remains a computational premise.

## Seeded continuation and accounting repair

B06, B09, B0a, B0d and B04 have independently replayed 21-turn witnesses in
`live-witness-*.json`. B09 was found by editing B06. B0a and B0d were found
in the shared native search. Up to four substitutions in the first two
witnesses, and up to two substitutions or a deletion and insertion in the
last two, found no further target under paired symmetries. The same bounded
search around B04 found no witness for the remaining B03. These restricted
searches supply no exclusion.

The original shared search can rebuild a large left bucket in multiple
batches. It rereads the right stream for each batch. The original receipt
assertion assumed one read and stopped one attempt. The v2 check accepts a
positive multiple of the right-stream size and retains the native per-batch
checks. `repair-regression.json` and `repair-regression/` record a bounded
3,000-bucket regression including multi-batch cases. The old code and
receipts remain available for audit. No failed attempt counts as an exclusion.

The seeded driver verifies B09 before skipping it, preserves the original
plan and journal, and pins the repair sources in `decision/repair-plan.json`.
The combined cap includes prior attempts and the recorded regression allowance.
Use the same model digest as `decision/plan.json`. From the repository root

```sh
d=lower/h200/center-fibers-audit/boundary-b
python3 -B "$d/seeded_v2.py" --out "$d/decision" --scratch /tmp/fto-b-work \
  --model /path/to/model --seed "$d/live-witness-B09.json"
python3 -B "$d/audit_v2.py" "$d/decision"
```

`result-seeded.json` includes the separately verified seed when the driver
stops. `audit_v2.py` audits the search receipts; the seeded driver also
checks the seed. A target remains unknown unless its witness replays or
its entire conditional decision search completes. Even positive answers
for all B controls do not prove the full named slices.

## Completed decision

The final audit found 21-turn witnesses for B04, B06, B09, B0a and B0d.
B03 had no meeting across all 416,888 edge buckets. Its declared arrival
masses were 216,004,539,696 left and 57,898,346,017 right. The right stream
was reread in 39 buckets, bringing actual right visits to 57,908,492,947.
The journal totals 11,639.167 seconds, including the regression allowance
and failed attempts. No paid compute was used.

Conditional on the native search and physical model, B03 needs more than
21 turns. The separately replayed 23-turn word is in
`B03-upper-witness.json`, so its distance is 22 or 23 under those assumptions.
The unmodified fixed-side 2+21 plan requires every selected full state to
solve in 21 and therefore fails under the same assumptions. This does not
refute a global upper bound of 23. The separate review's `B03_PATCH.md`
describes a conditional bypass for the B03 orbit, with joint exceptions
requiring a new intersection check if more orbits are removed.

Run the following from the repository root to audit the archived receipts
and replay the positive words without repeating the native search.

```sh
d=lower/h200/center-fibers-audit/boundary-b
python3 -B "$d/final_audit.py" "$d/decision"
```

The audit checks receipt accounting and source hashes. It does not
independently implement the native equality search or prove it in Lean.
