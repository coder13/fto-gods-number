# FTO in 31 turns · a plan for one H200

**The proven upper bound remains 32.** The best next test is to run the
small direct scorer first and retain only unfinished corner arrangements.
The larger tables fit the rental. They earn their build time only if many
different groups of starts can reuse the same finishes.

## What the hardware buys us

The earlier DigitalOcean machine had one H200 reporting 143,771 MiB
(140.40 GiB), 24 vCPUs, 235 GiB of host RAM, a 720 GB NVMe boot disk
and 5 TB of local NVMe scratch. The earlier runtime reported CUDA 13.1
and driver 580.196.11. All new measurements below used Bespin's RTX 3050.
The H200 measurements from the 32-turn work do not time this algorithm.

| Resource | Job |
|---|---|
| H200 | Keep scores in memory, try both face classes and compact exceptions. A block handles all 960 fixed-corner completions of one base with 192 threads. |
| 24 vCPUs | During table assembly, two groups of six build and verify tables while twelve replay physical words. For a reused CPU reference the builders may use eleven each. The separate detour job uses ten for enumeration, twelve for replay and leaves two for I/O and the GPU driver. |
| 235 GiB host RAM | Hold the two rank tables (3.84 GiB combined), witness data, reference results and two active build buffers. Allow the OS to cache the on-disk tables. The largest single packed panel is under 9 GiB. |
| 5 TB scratch NVMe | Write panels atomically. Read them back against regenerated masks. Keep ordered traces and their hashes until replay passes. The full trial needs about 104 GB of scratch before optional derived inputs and build products. The label job asks for 19 GB separately. |
| 720 GB boot NVMe | Keep the toolchains, frozen inputs and small audit files here. Copy evidence off the machine before releasing it. |

The sizes below include the device score path, buffers for the fixed pilot,
descriptors, padding and compressed rows. CUDA context and driver overhead
are additional. Use `--plan` without a GPU. The default reserve is 1 GiB.

| Profile | Resident panels | Explicit device allocation | Status |
|---|---|---:|---|
| `scores` | Original scores only | 0.78 GiB | Tested |
| `partial` | Four panels with both budgets | 2.57 GiB | Built and compared with direct scoring |
| `nine` | All 27 panels at 22 moves | 27.35 GiB | Sized, full run pending |
| `full` | Those 27 plus 12 panels at 21 moves | 95.78 GiB | Sized, full run pending |

Even `full` leaves 44.62 GiB before overhead. A future streaming census
could put both ranks on the device, use two 12 GiB work buffers for
overlapping transfers and still have 16.77 GiB of headroom. These are
capacity estimates. The current experiment reads ranks on the host
and streams panel data in chunks up to 64 MiB. It allocates no speculative
work buffers.

## Where the saving came from

A base fixes the edges and both sets of centres. On the selected
27,734 bases in `upper/results/repair/ten29.tsv.gz`, vary **all 960**
fixed-frame corners. Both face classes need at least nine moves to an
ordinary target and ten to a short one. This selection is deliberately
narrow. It provides 26,624,640 indexed starts, without a claim that
different bases have disjoint symmetry orbits.

Try the first available route in each column, in the order A9, B9, A10,
B10. Nine turns leave 22 to finish. Ten leave 21. A missing route supplies
no hit. A single valid solution suffices.

| Choices allowed | Indexed starts without a witness |
|---|---:|
| Nine-turn first entrances on either face class | 376,785 |
| Ten-turn first entrances to short targets on either class | 32,070 |
| All four first choices, compared on the same starting corners | 475 |
| Further entrances for these 475 starts | **0** |

Those 475 are spread over 251 bases, with at most eight per base.
The last pass tested 878 endpoints. Of the resulting words, 233 use
31 moves. A word of that length gives no lower bound on the distance.

The independent Rust replay rebuilt and checked a full word on all
72 physical stickers for each of the other **26,624,165** starts. The
last 475 pass both sticker encodings and the Lean kernel. The theorem
`Fto.Sliced.Mixed31.solved` includes their symmetry images. The large
native replay, the sample selection and the compact coordinate maps
remain external checks.

### Spend the memory where it saves work

| Search | Finish probes | Time per GPU pass |
|---|---:|---:|
| Record all four choices where available | 100,856,640 | 409.70 ms |
| Stop after the first success | 27,046,203 | 96.72 ms |
| Scan destination corners first and bring back only misses | 27,046,203 | 93.25 ms |

These are means of nine passes on the shared 3050 in
`upper/results/mixed31/mixed31-sparsegpu.log`. They time kernels only.
Every result agreed with the CPU reference, including which first
route won. In an earlier independent eleven-pass comparison the first
success rule gave a 4.23× speedup. The four-panel cache served only
353,598 of the short-circuited probes and took 83.24 ms versus
82.24 ms without it, plus 0.56 s to load.

The later nine-pass test in `mixed31-compact.log` used the destination-first
kernel with the same four panels. It measured 77.23 ms with the cache
and 78.48 ms without it. The 0.462 s load alone would take 373 batches
to recover at that small difference, even before building and verifying
the panels. These timings vary with contention. Compare only times within
the same run. The result gives little reason to pay for a large cache
until the groups that can reuse it have been counted.

After early stopping, 26,656,097 probes used a nine-turn entrance and
only 390,106 used a ten-turn entrance. The latter is **1.44%** of the
remaining work by probe count in this trial. That is why `nine` is the
first large cache worth testing. The extra 21-move panels cost another
73.4 GB of payload. Their value could be different on a rank-ten job.

In the destination-first version only 413,581 corner arrangements
(1.55%) had to go back through the first word. The kernel stores those
indices in shared memory. On the B side, the frame change has order
four on fixed corners. The program compares three applications with the
independently inverted mapping for all 960 corners and checks every
inverse move. Using the same frame change just once to come back failed
this check.

`Fto.SparseCorner31.identify` proves that reversing the shared word on
the corner labels and restoring the original base recovers the start.
`Fto.SparseCorner31.mixed` proves that it suffices to supply alternative
solutions on that list, given a sound list of terminal misses. The list
can overestimate the misses. Validating the correspondence between the
native index and the Lean model remains necessary.

### Why the tables fit

For each budget and solver shape, the builder uses the normalizations
actually present in the table. It selects the opposite-centre representative
with the smallest reported number of misses, breaking ties by rank.
Of 14,414,400 raw keys, 10,431,424 representatives remain. Of these,
4,206,942 have nonempty miss sets. Each row has 933,120 possible shifts.

A bitmap for every nonempty row would take 490,697,714,880 bytes.
The builder chooses a bitmap or a compressed sorted set of failed shifts
with Elias–Fano encoding. Empty and full masks need no payload. At
directory stride eight, the planned payload is **101,783,819,472 bytes**.
An absent key falls back to direct scoring. A failed cached normalization
still permits all other normalizations. Every built row, including rows
reported empty, gets regenerated from the original scores and checked.

The pilot tested nine rows from each of the 39 panels. Two CUDA access
orders checked 655,050,240 lookups against 327,525,120 reference bits.
Four full panels passed CPU build and readback across 288,345,277,440
shifts. The larger tables have only been sized. The offline format test
also exercises 80 masks and rejects all 80 deliberately corrupted
references.

## Separate progress on the 31-turn bound

The label 7 calculation uses the earlier choice of short targets.
All eleven shapes were searched through five detour moves, with a
sixth step on the ten shapes still contributing to the estimate.
The frontiers cover 8,277,147,648,000 weighted starts. The search
began with 1,045,159,812 unweighted records lacking a direct finish.
Independent physical replay verified **1,044,854,057** solutions within
22 moves. Of 305,755 records left by this search, 15,357 belong to
shape 1, already covered by a separate proof. That leaves **290,398**
unweighted records in this particular family.

| Conditional calculation | Before | After |
|---|---:|---:|
| Weighted residual for label 7 | 355,774,224 | 5,627,472 |
| Maximum positions outside 31 | 4,782,743,065,920,061,166 | 4,642,790,313,224,574,830 |
| Minimum share within 31 | 99.98477227% | **99.98521787%** |

The upper estimate fell by 139,952,752,695,486,336 positions. The
original depth-three counts were reconciled at the same offsets.
The logs are in `upper/results/mixed31/seven-*.log`. Shape 1 used
the CPU. Shapes 2, 3 and 4 used CPU depth six and GPU early passes.
The remaining seven shapes used CUDA through depth six.

The counting theorem `Fto.LabelChoice.Seven.outside31Choice` still
assumes the native counts, partition and transport of physical states.
The ceiling counts possible exceptions. It does not measure proof progress
or identify an actual position requiring 32 moves. The dominant two
rank-nine contributions with only long destinations still sum to about
2.94 quintillion. The next proof priority is to intersect alternative
finishes for these groups without expanding every corner and centre lift.

## Decision on a five-hour rental

Reserve 75 minutes of a five-hour window for uncertainty. The planned
work, including setup, hashing, audits, replay, remaining cases and
export, must then fit **225 minutes**. The 80-minute projection for the
old 32-turn computation cannot be carried over. For perspective,
processing all 2,127,853,753 rank-nine slots in that window would need
157,619 fully resolved slots per second even with zero setup time.

For repeated groups, measure the fastest correct direct and resident
variants on the same inputs. Divide the measured build, verification
and load time by the measured seconds saved per batch, rounding up.
The runner reports a null break-even count when no saving is measured.
Check elapsed time including CPU work too. In a clean direct trial on
Bespin, physical replay and late checks took 114 seconds while the GPU
benchmark ran alongside them. Speeding up only the GPU cannot remove
that cost.

**Hold the rental for now.** A justified full run needs a complete list
of remaining groups, a bound or measured cost for the difficult tail,
and an independent way to reconcile the partition with the solved
exceptions. No existing command here establishes the universal 31-turn
claim.

## Reproduction

From the repository or source kit root, use a C++17 compiler, Python
3 with assertions enabled and the pinned Lean toolchain. The small
check replays the saved late words, reconciles summaries, tests the codec,
compares generated Lean modules and rebuilds the proofs. It does not
repeat the full searches.

```sh
bash upper/check_mixed31.sh
python3 -B upper/h20031.py scores --plan
python3 -B upper/h20031.py partial --plan
python3 -B upper/h20031.py nine --plan
python3 -B upper/h20031.py full --plan
```

For GPU work use an existing Linux host with one NVIDIA GPU, CUDA,
OpenMP, Cargo and Rust 1.99.0 as tested. Use NumPy for the detour
job. The source kit omits the large binary inputs and Rust dependencies.
The seven inputs for the main job are named and pinned in
`upper/results/mixed31/finish31-inputs.sha256`. Keep them in `data/upper`
with `words.bin` either there or under `trace16/`. The runner can derive
`score21.bin` and `short.bin` when absent, with `cover.bin` required
for the latter. It checks the resulting hashes. The full repository
documents the earlier stages in `upper/REPRODUCE.md`, `upper/REPAIR.md`
and `upper/CORNER_TAIL.md`.

Use fresh output directories on scratch. Set `SCRATCH` to the actual
mount point. These commands do not provision or release a server.

```sh
set -eu
: "${SCRATCH:?set SCRATCH to a writable NVMe scratch directory}"
python3 -Bu upper/h20031.py scores --work "$SCRATCH/direct"
python3 -Bu upper/h20031.py partial --work "$SCRATCH/four" \
  --bin "$SCRATCH/direct/bin" --reference "$SCRATCH/direct"
```

Only after inspecting the timings and the workload, run the larger
measurements individually. `--reference` rechecks the fixed CPU data,
word list and hashes and records that the large physical replay was
reused. `--reuse-nine` requires the earlier panels to stay in place
and verifies them again.

```sh
python3 -Bu upper/h20031.py nine --work "$SCRATCH/nine" \
  --bin "$SCRATCH/direct/bin" --reference "$SCRATCH/direct"
python3 -Bu upper/h20031.py full --work "$SCRATCH/full" \
  --bin "$SCRATCH/direct/bin" --reference "$SCRATCH/direct" \
  --reuse-nine "$SCRATCH/nine"
```

The job checks free memory at startup and before launching the benchmark.
On a shared GPU, `--wait-memory` gives each check a timeout in seconds.
Another process can still race an allocation. Accept only an exit code
of zero and `passed.json`. These files certify a matched pilot only.

To reproduce the separate label calculation, also provide `near5.bin`,
`far5.bin` and `orbit-jumps9.bin`. Use absolute paths. The CPU producer
closes each frontier before CUDA reads it. While the CPU replays
the ordered trace, the GPU tests only the remaining positions at depth
six. The CPU verifies that both stages agree on the exact handoff.
The combined CUDA mode includes both short returns and the length-six
returns. On shape 2 it reproduced the CPU file of 15,214 survivors
byte for byte.

```sh
repo=$PWD
cd data/upper
ANCHORS="$SCRATCH/direct/bin/anchors" \
  bash "$repo/upper/run_seven31.sh" trace16/words.bin "$SCRATCH/seven"
cmp "$SCRATCH/seven/ClippedSeven.lean" "$repo/lean/Fto/ClippedSeven.lean"
```

The clean source kit passed the direct benchmark and the small proof
checks on Bespin. The packaged four-panel repeat rebuilt all four panels
byte for byte, then correctly stopped at the memory check when another
job occupied the GPU. Its separate CUDA comparison with the same bytes
passed. See `mixed31-kit.log` and `mixed31-compact.log` in the results
directory. The complete label shell pipeline was tested in stages.
The two larger configurations and the H200 timings remain untested.
