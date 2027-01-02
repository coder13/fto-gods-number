# Faster searches for a 24-turn candidate

The objective is to close a family as soon as all 11,520 positions have
solutions of length at most 23. A surviving row still needs an independent
exhaustive exclusion. Neither the order of the openings nor a timeout
supplies a lower bound.

## Using the CPU for the last position

**The two-thread helper reduced openings by 23.7% in replay across
13 selected families.** The next A40 batch is configured for a live
trial to measure total throughput, including CPU verification.

In the first 33 completed families of the A40 batch starting with 1161,
eight logged a point where only one of 11,520 positions remained.
From those entries to completion, the worker spent 722.4 seconds of
3,396.9 seconds of family search time (21.3%). This excludes startup and
time between families. Logging every 24 openings can miss short waits.

The new optional helper uses two CPU threads to try the remaining
position for up to 30 seconds while the GPU continues opening searches.
The CPU solver keeps its pruning tables in memory. It cancels stale work
when the GPU finishes first. The original GPU opening list stays intact.
A CPU timeout contributes no evidence.

### What changed in a real search

The copied checkpoint for family 1234 contained 276 GPU openings.
The pilot data, prior CPU bank and those openings covered 11,519 positions.
On the local Mac a two-thread attempt with a 60-second limit found a
22-turn solution for the final position in 21.0 seconds. Removing that
word left the ledger incomplete. Restoring it gave the same verified
11,520-row ledger as the one recorded in the project. Its SHA-256 is
`b46e98a9946cf978af67e3e63fa38442c9bb92cd254c4cbb3becfb895b4e6a28`.

The original A40 continued independently to opening 362. It performed
all 86 additional openings. Copy delay and CPU search time matter, so
this checkpoint comparison does not establish a wall-clock saving.

### Matched replay

On the first eight eligible families, the 30-second configuration used
**937 of 1,280 openings (26.8% fewer)** in each of two timed replays.
The CPU helped four families. Two of them, 1410 and 1135, account for
322 of the 343 avoided openings. An earlier 15-second run used 939
openings. Its checkpoint resumed with the helper off and required zero
new openings. All 92,160 family positions passed independent replay.

The next five eligible families used **674 of 832 openings (19.0%
fewer)**. Across both groups, the helper finished first in six of
13 families. The two groups together required 1,611 openings instead
of 2,112, a reduction of 501 (23.7%). All 149,760 positions passed
verification. Three families account for 458 of the 501 openings.

| Sample | Family | Existing worker | With CPU | Fewer openings |
|---|---:|---:|---:|---:|
| initial | 666 | 165 | 146 | 19 |
| initial | 1410 | 281 | 52 | 229 |
| initial | 1413 | 55 | 55 | 0 |
| initial | 1416 | 75 | 75 | 0 |
| initial | 1417 | 134 | 134 | 0 |
| initial | 1223 | 105 | 105 | 0 |
| initial | 1189 | 250 | 248 | 2 |
| initial | 1135 | 215 | 122 | 93 |
| follow-up | 1156 | 97 | 97 | 0 |
| follow-up | 1195 | 131 | 131 | 0 |
| follow-up | 1234 | 362 | 226 | 136 |
| follow-up | 1123 | 120 | 120 | 0 |
| follow-up | 1220 | 122 | 100 | 22 |

In this simulation, the CPU started working on 1234 as soon as the
remaining position became available. It finished by opening 226. The
separate real checkpoint experiment began later, at opening 276.

The replay runs the CPU solver locally. A temporary stand-in for the
GPU returns only the opening the worker requests, using archived hits
and expansion counts. The original receipts retain total hit counts
without per-hit multiplicities. The stand-in preserves totals and assigns
any extra multiplicity to the first hit. Both arms start without imported
ordering history. The control must match each archived stop. The two
arms must request the same opening sequence up to the earlier stop
and produce byte-identical receipts there.

An adaptive order within a block can differ from the archived run.
The replay approximates the GPU pace with the observed mean seconds per
opening after the first log entry with one position left. It accelerates
other sections and stops pacing after the CPU budget plus two seconds.
This measures a change in search work on selected families. Actual
throughput, competition for host CPU and memory, and rental savings
still need a live comparison. The earlier 20-family bank experiment
below used a different sample and its benefit cannot be added to this one.

### Repeating the test

Use the repository root, the corresponding archived snapshot and pilot
seed archive, and the existing pruning tables. The benchmark works in
temporary directories and starts no GPU or network job. Staging warns
about already completed families, as expected for a retrospective test.

```sh
cargo build --release --locked --manifest-path upper/Cargo.toml --bin target-cpu
bin="$PWD/upper/target/release/target-cpu"
tables="$PWD/data/upper/local-tables"
python3 -B lower/h200/cpu_bench.py --snapshot "$SNAPSHOT" --seeds "$SEEDS" \
  --binary "$bin" --tables "$tables" --ms 30000
```

Append `--skip 8 --count 5` to replay the second group.

### Enabling one CPU-assisted A40 batch

The next A40 target batch in this checkout is queued for two CPU threads,
a 30-second attempt and one position left. Use the usual `target_stage.py`
and `runpod_target_upload.py` workflow. Build a fresh archive from the
remaining jobs. Existing archives and running jobs keep their original
configuration. The packager prints `CPU helper included` and the binary
digest. The executable for this trial is a static x86-64 Linux build
with SHA-256
`05cebbd3c376dc8b4663e8fada863334c4b330672d2dcedd14936dee742edb08`.

The local queue lives under `data/target-cpu-next`. The packager verifies
the digest and includes the binary at `data/bin/target-cpu`. Preparing
a package, running an offline benchmark or failing to upload leaves the
request pending. The normal uploader records the request as launched
only after it receives a positive process ID for an archive with the
matching digest and queue token. This acknowledges launch. Check
`cpu-ready` in the copied log to confirm that the solver is running.
The next fresh package after acknowledgement returns to the ordinary
GPU setup. Previously generated packages retain their contents.
An explicit `--gpu-only` on the staging command bypasses the queue.

The packaged helper starts its two threads alongside GPU initialization
and generates the two pruning tables in memory. This avoids transferring
about 989 MiB of table files. A local native test took 85.8 seconds to
generate them. Linux startup time and the impact on GPU throughput
remain to be measured. No position timeout starts before the helper
reports readiness. If it fails to start or exits, the GPU continues.

Look for `cpu-starting 2 30000 1 in-memory`, `cpu-ready`, `cpu-attempt`
and `cpu-assisted` in the search log. A `cpu-disabled` line signals
fallback. Compare seconds per opening, total openings per family and
audit lag with the preceding run. Count only independently verified
families. Review the live result before queueing another trial.

To recreate the executable on an x86-64 Linux build host with the Rust
musl target installed, run the following from the repository root.
The final command queues one trial and refuses to replace a pending one.

```sh
cargo build --release --locked --manifest-path upper/Cargo.toml \
  --target x86_64-unknown-linux-musl --bin target-cpu
python3 -B lower/h200/next_cpu.py upper/target/x86_64-unknown-linux-musl/release/target-cpu
```

A worker with existing table files can instead use `FTO_CPU_HELPER`
and `FTO_CPU_TABLES` set to absolute paths for that host. This overrides
the packaged executable. The defaults are `FTO_CPU_THREADS=2`,
`FTO_CPU_MS=30000` and `FTO_CPU_LEFT=1`. Independently verified solutions
remain reusable without the helper. The CUDA executable and its plan
fingerprint are unchanged.

### Computing solutions ahead of the GPU

Short 1.8-second CPU attempts on nine families supplied 45 verified
solutions in 146 attempts on positions missing from the prior bank.
These can overlap later GPU hits, so their count does not predict how
many openings they will avoid. The additional 22-turn solution for
1234 brings the combined collection to 46 distinct verified entries.

```sh
python3 -B lower/h200/prepare_cpu.py --binary "$bin" --tables "$tables" \
  --dest "$AHEAD" --threads 2 --ms 1800 1137 1191 1129
python3 -B lower/h200/target_stage.py --jobs "$JOBS" --seeds "$SEEDS" \
  --ahead "$AHEAD" --output "$ARCHIVE"
```

The archive builder checks each supplied solution against the selected
catalogue family. The worker saves separate, checksummed `ahead.json`
and `assist.json` files with the physical positions and move sequences.
Restart, audit and ledger collection replay the solutions on the physical
and projected models. No CPU result certifies that a position needs 24
moves. A surviving candidate still needs an exhaustive exclusion.

## Earlier optimization results

- A fixed sample of 20 families saved **268 of 3,513 openings (7.63%)**
  by adding previously computed CPU solutions. All savings came from
  four of the first 12 families. The next eight showed no reduction.
- Checking the opening lists for every additional family fell from
  **94.02 s to 14.78 s locally**. Both ordered lists matched for each
  of the 1,407 families.
- Replaying the same merged receipts twice took **3.52 s before and
  2.82 s after** the latest reader change. Every output byte matched.
- The alternative opening order remains below the promotion threshold
  on this sample. An independent trial using solver distance tables
  gave mixed results.
- The experimental edge index removes a dependent lookup for **99.69%**
  of possible edge arrangements. All entries matched the original index.
  None of the isolated engine changes has a measured GPU speedup.

## Avoiding repeated searches

The previous queue ended with 1177 and 1183. Replaying the older physical
archive verified all 11,520 positions in each within 22 turns. A proposed
512-family queue overlapped the new ledger at 1134. Verification of that
ledger left 511 jobs, starting with 1161, 1167 and 401. The staged archive
contains no receipts from 1134. The GPU worker digest is unchanged.
The first copied plan for 1161 matched that digest and the expected
catalogue body. Its worker restored 14 scheduling comparisons and added
five positions from CPU witnesses.

The queue checker replayed all 27 entries from the A40 completion list
and all 51 additional families in the original compact ledger. Family
1120 appears in both lists. The 511-job queue had no overlap with either.
All 1,438 catalogue bodies had distinct symmetry fingerprints under the
solver's 576 group actions.

From the repository root, run this before preparing a fresh batch. Supply
the same filtered JSON file to the staging script and the copier. An
empty result means no new target jobs are needed.

```sh
python3 -B lower/h200/remaining_targets.py proposed.json remaining.json
```

The check preserves queue order. For proposed jobs listed in either
completion index, it recovers the physical solutions or compact ledger,
checks the exact catalogue body and verifies every corner. Invalid or
missing evidence stops the refresh before it writes a new queue. Staging
also warns about overlap without changing explicit benchmark requests.

## Opening checks before search

The physical checker verifies the 576 fixed frame actions once per move
table. It compares each body separately. A change to any of the first
face's three center stickers rules out an action because all three are
individually present in the body projection. Every remaining action goes
through the full projected comparison. The independent native calculation
composes 60-site pullbacks backwards. The physical calculation applies
72-site permutations forwards.

Families share a checked opening list only when the full physical action
set, first-turn representatives, prefix count and ordered native list
agree. The original and revised checkers produced byte-identical ordered
native and reduced lists, including counts. Each local comparison used
a new process and included serialization to compressed output.

| Input | Previous | Revised |
|---|---:|---:|
| 511 scheduled families | 37.33 s | 6.47 s |
| All 1,407 additional families | 94.02 s | 14.78 s |

The larger run contained 13 distinct physical action sets. The full
regression checks the original digest of 62,808,925 uncompressed bytes.
It also tests all 69,905 native words through length four, compares
center rejection with full projection on five bodies, and checks that
altered census inputs cannot reuse a cached result. A fresh staged
replay of 1414 and 1416 matched the live stops of 29 and 75 openings
and both independent audit distributions. Setup time is only a small
part of a deep GPU run.

## Additional physical solutions

The original target worker used the depth-22 and depth-23 pilot receipts
and prior checkpoint hits. It omitted the CPU solutions used by the
shortlist. The new target archive includes a small TSV per family when
available. The bank has 5,607 physical solutions across 1,324 families.
Only words with at most 23 turns qualify. The worker checks each word in
its physical orientation, maps it to the exact body, and takes its corner
orbit. The separate auditor replays each supplied image on both models.
Keep the staged pilot TSVs with the pilot receipts for independent replay.

The first ten fresh depth-23 families following the mixed-depth runs
gave these stopping points in the original shard order. The revised
counts use the CPU bank only. All ten family rows of the table represent
individually verified sets of 11,520 solutions.

| Family | Original openings | With CPU words | Saved |
|---:|---:|---:|---:|
| 1225 | 160 | 138 | 22 |
| 1175 | 233 | 182 | 51 |
| 1237 | 522 | 522 | 0 |
| 1179 | 198 | 134 | 64 |
| 1186 | 106 | 106 | 0 |
| 1149 | 158 | 158 | 0 |
| 1145 | 324 | 324 | 0 |
| 1151 | 124 | 124 | 0 |
| 1244 | 136 | 136 | 0 |
| 1204 | 125 | 65 | 60 |
| **Total** | **2,086** | **1,889** | **197** |

This selected sample saved 9.44% of shard executions. It is too small
to predict elapsed time or cost across the catalogue. Adding replayed
solutions can only move the stopping point earlier or leave it unchanged
for the same opening order.

Two subsequent fresh runs provided a further test. Family 1232 closed
at 271 openings with the extra CPU words, down from 342. Family 1134
required 126 in both runs. Across these 12 runs the totals are **2,554
versus 2,286 openings**, a reduction of **268 (10.49%)**. All 138,240
positions passed replay. The later duplicate 1177 would have needed
132 openings instead of 143. It is excluded from this comparison because
its earlier complete ledger can avoid the entire search.

### First eight families from the refreshed queue

Family 1161 closed at 118 openings in 166 seconds after the body started.
The live audit and a separate local replay both verified all 11,520
positions. Exactly 770 supplied words used 23 turns. This does not say
they are optimal. With the pilot receipts and 76 new openings, the CPU
bank covered one extra position. That advantage disappeared by opening
118. Replaying the complete order without the bank also stopped at 118.

| Family | Without CPU words, replayed | With CPU words, observed |
|---:|---:|---:|
| 1161 | 118 | 118 |
| 1167 | 130 | 130 |
| 401 | 104 | 104 |
| 666 | 165 | 165 |
| 1410 | 281 | 281 |
| 1411 | 54 | 54 |
| 1412 | 52 | 52 |
| 1413 | 55 | 55 |
| **Total** | **959** | **959** |

Across all 20, the check covered **230,400 positions** and the counts
were **3,513 versus 3,245**. This compares stopping points for the same
openings. It cannot predict GPU elapsed time. In particular, family
1410 remained one position short through opening 280. Opening 281
supplied a valid 23-turn word. An earlier timeout would have left the
question unresolved.

To reproduce, run from the repository root with HANDOFF pointing to the
extracted fto-lower-handoff and SNAPSHOT pointing to the runpod-hist
snapshot. The replay stops on a gap in the original search order. Use
target_ledger.py instead for unordered or resumed positive searches.

```sh
u=lower/h200
python3 -B "$u/positive_bank.py" "$HANDOFF/rank"
python3 -B "$u/target_replay.py" --pilot "$HANDOFF/data/pilot" \
  --search "$SNAPSHOT/data/search" 1225 1175 1237 1179 1186 1149 1145 1151 1244 1204 1232 1134
# NEXT_SNAPSHOT points to the refreshed batch's copied snapshot
python3 -B "$u/target_replay.py" --pilot "$HANDOFF/data/pilot" \
  --search "$NEXT_SNAPSHOT/data/search" 1161 1167 401 666 1410 1411 1412 1413
```

## Opening order

The staged target runner requests `--adaptive-openings`. Within a worker
process it compares the standard order to an alternative using the same
96 openings at a time. The alternative ranks depth-22 pilots by hits per
unit of work, then alternates exploration with nearby openings sharing a
productive three-turn prefix. The exact depth-11 frontier size estimates
work. The experiment only changes order. Every block must be a permutation
of the original block, and a family with existing depth-23 receipts keeps
the original schedule.

Each completed window with new evidence records how much estimated work
each order would need to reach the last new corner orbit in that window.
Partial windows are ignored. There are no extra GPU probes. The log format
is `ordering family offset policy baseline_work alternative_work`.
Results are grouped by stabilizer order and by initial versus later
windows. The alternative runs only after at least six informative windows,
a majority of wins and more than 5% less aggregate estimated work in the
last 32 such windows. It switches back when the comparison fails. These
are conservative tuning choices. This score is a proxy for reaching rare
rows and does not demonstrate a wall-clock speedup. Removing the flag
disables the experiment while retaining the CPU bank.

### Carrying results between batches

The manifest copier saves scheduling comparisons locally under
`data/target-history/order-v1/` once a family has a complete supply
record and independent audit. The cache is local to this checkout.
Each family contributes at most one file, even when polls repeat.
Staging automatically loads recent checksummed comparisons, excluding
the scheduled IDs. A missing cache starts cold. Removing the scheduling
flag makes the worker ignore all order hints. This cache cannot mark a
shard complete or supply a solution.

Replaying the ten families above yielded nine informative initial windows
and two later windows. The alternative won four of nine initial windows
and used 1.68% more estimated work in aggregate for those windows.
The initial order stayed on the baseline. The later windows had too
little evidence to switch. Family 1204 closed after 65 openings, so its
partial window did not enter the comparison.

For stabilizer order eight, including 1232, 1134 and the first four
refreshed families gave eight wins in 15 informative initial windows
and 4.84% less estimated work. This falls short of 5%. In three later
windows the alternative won once and used 21.55% more work.
Family 1410 belongs to a separate group and tied in its initial window.
The next three families closed before 96. The comparison is now recorded
on the 96th observation even if the search exits immediately. Tests cover
stops at 95, 96 and 97 and both scheduling choices.

### Distance-table ranking trial

An offline test used the 12 historical families plus 1161, 1167, 401,
666 and 1410. After the pilots, bank and first 24 openings, it scored
one representative for each of 353 missing corner orbits against the
next 72 openings. Both models agreed on all 25,416 moved positions.
The score took the larger of the solver's AE and CB distances in each
of two orientations and then the smaller of those two values. A recorded
hit on any member of the orbit counted.

Of the 353 orbits, 317 had a hit in that block. Sorting separately for
each such orbit reduced the average estimated fraction of work to its
first hit from 24.9% to 22.9%. A worker must use one shared order.
Sorting by summed score weighted by inverse orbit size used 0.61% more
work to reach the last new orbit in the 12 earlier families and 4.48%
less in the five newer families. Reranking after each discovery gave the
same split. The last new orbit in a block need not close the family.
These exploratory rankings are disabled.

### Independent audit

The target auditor checks each source receipt, combines the shortest
direct words across sources, and expands each covered symmetry orbit
once. A separate process still verifies the complete physical output
against both puzzle models. Local timings below use identical input
folders for both versions. These times exclude the GPU search and log
polling. The auditor normally runs in parallel with subsequent searches.

| Family | Previous seconds | Combined seconds |
|---:|---:|---:|
| 1145 | 8.71 | 6.35 |
| 1151 | 7.46 | 5.23 |
| 1244 | 8.13 | 5.02 |
| **Total** | **24.30** | **16.61** |

All three replayed solution-length distributions matched. Timings are
single local measurements with totals calculated before rounding.
The new watcher reads only appended log bytes, handles partial lines
and drains the final log before exit. It polls every two seconds.

### Reader and verification timings

The merged target reader replays words backwards using inverse move
tables and forwards using precomputed move permutations. The independent
checker still validates original receipts. The separate sticker replay
applies physical move maps in sequence and checks the resulting frame.

| Local work | Original | Revised |
|---|---:|---:|
| 384 merged receipts with 107,800 corner hits | 5.11 s | 1.55 s |
| Verify 11 family ledgers with 126,720 positions | 17.64 s | 4.53 s |
| Audit the three families above after combining words | 16.61 s | 10.05 s |
| Restart 1232 with 260 saved and 11 remaining openings | 9.30 s | 5.94 s |

These are local CPU measurements. The protocol test reconstructed
messages from saved receipts, preserving total multiplicity because
per-hit multiplicities are not archived. It produced identical receipt
bytes. The ledger records and all three audit distributions matched.
The restart used two trials per version with a replay worker. It compared
all 271 resulting files against the complete reference run. The restart
now fully checks each saved receipt once, then requires the same plan
and a matching checksum before using it again. Pilot hits never retire a
required opening. The full final review is unchanged.

### Further reductions in repeated work

These comparisons cover different operations and do not add together.

| Local operation | Previous | Revised | Matched output |
|---|---:|---:|---|
| Compare stopping points for 1204, 1232, 1161 | 20.84 s | 12.57 s | 3 compressed ledgers |
| Collect positive ledgers for 1204, 1232, 1161, 1167, 401 | 17.74 s | 7.95 s | 5 compressed ledgers |
| Read the 384 archived receipts twice, reversing trial order | 3.52 s | 2.82 s | All 768 receipt files |
| Collect 1410, 1411, 401, 666 after the reader change | 5.69 s | 5.27 s | 4 compressed ledgers |

The first change keeps the best word seen through the bank-assisted stop,
then audits the remaining baseline without importing later words. It avoids
copying and rereading the prefix. The second change checks every positive
receipt against its plan, range, expansion counts, hit totals and both
directions of each word. Only positive ledger collection uses that faster
file reader. Independent audits and checkpoint validation retain the original
receipt checker. The final ledger still replays every position on both models.

The last two rows compare precomputed pairs against triples with redundant
decoding removed. The profile for the four-family sample previously showed
790,475 calls to parse, including three per hit. The revised reader checks
the inverse with the original parser before decoding the same validated
digits for forward replay. All 4,096 triples were checked on distinct site
labels. An isolated staged worker fed saved results for 1411, 1412 and
1413 reproduced the live stops and independently audited distributions.

## Upload and checkpoint copies

The uploader now references the actual bootstrap path. It verifies hashes
even when Python assertions are disabled. A simulated lost acknowledgement
after part 26 of a 32-part archive required six more part transfers and
restored the original file byte for byte.

On a local copy of 2,566 files across 12 families, a simulated 512 KiB
response limit produced 95 fetch requests with the old copier and 71 with
the adaptive copier. Successful payloads fell from 29.20 MB to 24.18 MB.
Two additional calls checked the final receipt digests. Local processing
rose from 5.28 s to 6.37 s. Network and provider latency were absent, so
this result does not establish a speedup on a live rental.

Large final indexes now bind the ordered filenames to a checksum, then
verify batches of up to 2,048 receipts. Timed-out digest batches split
again. A worker exiting during a multi-page copy requires a fresh complete
check before the exit marker is installed. Use a fresh destination per
rental to keep previous exit markers and unrelated receipts separate.


For newly staged target jobs, runpod_paged_pull.py accepts the same
manifest, pod ID, name and destination as runpod_target_pull.py. A normal
unchanged poll uses one identity check and one compressed index/log
request for the whole manifest. Large responses split into pages. A
completed snapshot is checked by hashing ordered names and receipt
contents on both machines. Copiers retain the pod by default. The local
cutoff observer also retains it by default. Explicit deletion requires
`--delete-after-verified` on the target copier or `--delete-at-cutoff` on
the observer. Keep the provider cutoff in place. Review the search and
copied evidence before deliberately removing a pod.

## Isolated GPU experiments

The direct-goal.patch variant packs three lookups indexed by the first
edge. It rejects impossible second and third edges before comparing all
36 bytes of every possible goal. Construction checks the frame labels
and verifies every goal. Across 393,484 CPU comparisons there were no
differences. Four runs of 8,388,608 isolated lookups took 44–59 ms with
the original and 9.7–11.3 ms with the direct lookup. These timings cover
a single CPU operation. CUDA compilation and A40 wall time remain untested.

The center-polynomial.patch variant evaluates six-digit chunks with
32-bit arithmetic. The largest label is 35, so the largest chunk is
35 × (31⁶ − 1) / 30 = 1,035,420,960. The pairwise merge uses unsigned
64-bit wraparound. All 289,792 comparisons matched the original and an
independent sequential calculation. CPU timings were mixed and do not
establish a speedup. This variant is isolated for a future comparison.

The moved-row.patch variant evaluates the filter and the goal against
the permuted parent. It constructs the full child only on a hit or
continuation. In the first 12 historical families plus 1161 and 1167,
2,802 checked receipts had 2,186,461,776,384 candidates at the first
filter. Only 96,534,549,253 passed (4.4151%). Through the final layer
there were at least 3,419,500,333,584 candidates. Charging every retained
row and every raw hit separately leaves at least **3,316,745,824,178**
logical child constructions that could be avoided. These counts do not
measure memory traffic. Every candidate still gets its required checks.
The fast-index test compared 131,072 moved keys and exercised goals even
with an empty continuation filter.

The packed-edge.patch variant keeps the ten-bit transporter and encodes
a small singleton representative directly in the other 22 bits. Codes
from 3,670,016 upward index an exception table. Of 239,500,800 entries,
238,748,544 use the direct route, 195,840 use a large singleton and
556,416 use a tied stabilizer. The extra tables shrink from 5,841,840 to
38,924 bytes. The main 958,003,200-byte array is unchanged. The CPU test
checks every descriptor and tie, then compares 524,288 keys with the
previous implementation and 9,824 against all 576 symmetries. CPU timings
overlap. The benchmark uses about 1 GiB of host memory during the census.

The sparse-frontiers.patch experiment accumulates partially filled forward
batches at all filtered depths and drains them shallow to deep within each
shard. It is outside the staged production engine. The CPU differential
includes repeated shards, switched bodies, small batches, zero radius,
and a synthetic excess of Bloom positives to exercise buffering.
The optional A40 comparison builds both variants in temporary directories
and measures identical depth-23 shards. It needs an idle card and two
reverse builds. Do not run alongside the live worker. A different binary
needs a fresh plan. Keep the original engine available for checkpoints.

```sh
cd lower/h200
python3 -B -m unittest geometry_audit_test adaptive_order_test order_history_test target_audit_test runpod_delta_pull_test \
  runpod_paged_pull_test runpod_guard_test runpod_pull_test runpod_target_upload_test \
  pilot_rows_test remaining_targets_test target_stream_test target_replay_test frontier_cost_test
python3 -B sparse_bench.py
python3 -B sparse_bench.py --variant goal
python3 -B sparse_bench.py --variant both
python3 -B sparse_bench.py --variant center
python3 -B sparse_bench.py --variant view
python3 -B sparse_bench.py --variant packed
python3 -B sparse_bench.py --variant all
# Bash or zsh, using the snapshot roots from the stopping-point comparison
python3 -B frontier_cost.py "$SNAPSHOT"/data/search/axis{1225,1175,1237,1179,1186,1149,1145,1151,1244,1204,1232,1134}.23 \
  "$NEXT_SNAPSHOT"/data/search/axis{1161,1167}.23
# Optional on an idle A40 with nvcc, within an approved compute budget
python3 -B sparse_bench.py --a40 --variant goal
```
