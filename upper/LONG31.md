# FTO in 31 turns · how far to search each finish

**32 remains the proven upper bound.** A full pass over one family of
143,890,103 candidate finishes shows why we should vary the search depth.
Two extra moves were enough to obtain the same improvement in our current
count as seven. Resolving every exception is a separate, harder question.

## What the full pass established

A nine-turn entrance leaves 22 moves to solve the puzzle. A label identifies
a family of entrances. A shape identifies a family of physical edge patterns
at the finish. A base fixes the edges and centres. Its corners can take
11,520 arrangements before fixing a reference frame.

For **label 23, shape 14**, we generated every row the 22-turn reference
lookup missed after trying all its normalizations. This covers all 369,600
centre keys and the four relevant edge offsets. A second CPU program
rechecked all 143,890,103 misses individually and reproduced the original
histogram of corner counts per base. We then searched for short detours
within the same 22-turn budget.

| Maximum detour | Rows still unresolved | Largest number at one base |
|---:|---:|---:|
| 0 | 143,890,103 | 252 |
| 1 | 143,890,103 | 252 |
| 2 | 36,015,433 | 95 |
| 3 | 13,674,573 | 54 |
| 4 | 4,852,625 | 27 |
| 5 | 1,137,532 | 15 |
| 6 | 280,233 | 9 |
| 7 | 73,203 | 6 |

Independent sticker replay verified **143,816,900** finishes from the
seven-step pass. Its remaining 73,203 rows occur on 68,584 bases.
Only one base has six. We also ran a separate two-step pass and replayed
all 107,874,670 successes. Every route decision and every remaining row
matched the corresponding part of the deeper pass.

The current accounting charges shape 14 for misses **above 172 or 191**
depending on the opposite face class. Both 95 and 6 give zero excess.
The two-step pass therefore suffices for these particular cutoffs. A tighter
cutoff, a different family or a proof of zero exceptions could require
more work. The open rows are search misses. Their true distances are unknown.

## Effect on the count

| Calculation | Conditional upper count outside 31 |
|---|---:|
| Earlier mixed search and label 7 | 4,642,790,313,224,574,830 |
| Choose the destination label and adjust cutoffs by shape | 4,298,466,248,828,771,711 |
| Include the full shape 14, label 23 pass | **4,298,412,371,232,276,723** |

This is a **7.42% reduction in the ceiling**. The first change accounts for
almost all of it. With the external assumptions below, at least
**99.98631433%** of 31,408,133,379,194,880,000,000 positions are within 31.
This percentage measures coverage. It gives no estimate of the time needed
to close the remaining cases.

## Why the counting argument works

Take the 56,215,569,576 projected starts that need nine moves to a
nonzero target and more than nine to a short target. There are 30,201
distinct sets of available long labels. Exactly 14,995,155,744 starts
have a single choice. The raw targets comprise 2,916 projections in
15 labels. Each projection has 81 ways to restore the edge information
omitted by the quotient. We call these lifts.

1. For each start, count the eligible opposite-centre assignments at each
   lift. One count includes ties with the other face class. The other
   requires the opposite class to need more than nine moves. These two
   conventions prevent double charging when both classes qualify. Sort
   each list of 81 widths in descending order and add the lists coordinate
   by coordinate to obtain the vector `W`.
2. Fix a cutoff `t_s` for each destination shape. At a destination base
   with `n` missing corners, count at most `t_s` against the eligible width
   and count the excess `max(n − t_s, 0)` separately. Every nonzero long
   target has the same multiplicities of destination shapes among its 81
   lifts. Repeat each cutoff with its multiplicity and sort to get `T`.
   The rearrangement inequality bounds the first part by `W · T`, even
   when the route permutes the lifts in the worst possible order.
3. For a label `j`, sum the excess over its bases with the audited shape
   weights to get `H_j`. A start that can reach `j` must respect the
   bound for each of its `q_j` raw target projections, so the average is
   sufficient. Choose a reachable label minimizing `H_j / q_j`. If
   `a_j` starts choose it, the total charge in fixed-frame units is
   `(W · T) / 12 + Σ a_j H_j / q_j`. The factor 12 converts the spatial
   corner count to the reference frame. The weights in `H_j` already
   include that normalization.
4. Apply the two charges to the existing partition, retaining the short
   and rank-ten contributions. The checker works with integer-scaled
   charges and rounds down only the final upper count. It recomputes the
   chosen labels by directly visiting all 30,201 sets. Optimality of the
   selected cutoffs is unnecessary.

The lift audit checked 447,120 physical patterns, 52,488 normalizations
and 37,260 representatives. Widths came from 10,568 edge orbits expanded
to 833,040 classes and 239,500,800 edge permutations. Before the new
detours, the 225 shape and label histograms matched the older aggregate
at all 463 cutoffs. The direct checks included 10,056,616 scalar probes
and 33 complete bases per shape.

## What Lean checks

* `lean/Fto/LiftWidth.lean` proves the rearrangement, clipping and
  assignment argument. `Fto.LiftWidth.shape14Early` proves that the
  two cutoffs allow stopping given the measured peak of 95 and a
  monotone refinement. `Fto.LiftWidth.Long31.outside31` checks the
  overall count using the seven-step data. The projection census, physical transport into
  each reachable family, correspondence of the histograms and verified
  words to the puzzle, earlier 23-turn finish and covering partition
  remain external inputs. This is a conditional theorem.
* `Fto.Sliced.Long31Late.solved` proves a 22-turn bound in the puzzle
  model for the 999 listed positions and their symmetry images by replay
  in the Lean kernel. The enumeration that selected those positions
  remains external.
* The independent Rust checker reconstructs complete words and tests
  all 72 stickers for the bulk runs. It checks the exact ordered
  subsequence of misses. Saved hashes distinguish bulk results from
  the smaller explicit words that ship with the checker.

## How the three labels were chosen

We drew 4,096 distinct normalized misses in each of 225 cells, using a
fixed seed per cell and rejection sampling. Counts per cell are equal
even though cell populations differ. The sample informs work selection.
It contributes nothing to the universal count.

Of 921,600 rows, 916,193 had a replayed solution through detour depth
seven. We chose three promising labels after examining the data.

| Label | All normalized misses | Sample | Left after five | Left after seven | Left after follow-up |
|---:|---:|---:|---:|---:|---:|
| 17 | 8,031,834,099 | 61,440 | 232 | 36 | 0 |
| 21 | 4,001,406,916 | 61,440 | 273 | 42 | 0 |
| 23 | 4,038,230,035 | 61,440 | 494 | 32 | 0 |
| **Combined** | **16,071,471,050** | **184,320** | **999** | **110** | **0** |

The 999 late solutions use 20 moves in eight cases, 21 in 93 cases,
and 22 in 898 cases. Two needed extra reference words reconstructed
from partial search hints. One needed a further setup turn. All went
through the same sticker and kernel checks. Another 5,297 sample rows
on the other twelve labels remain unresolved after seven.

The union of the three labels is available to 20,654,920,308 projected
starts, or 36.74% of this rank-nine group. A full proof also needs
other labels, the rest of the partition and coverage of every exception.

## Using the H200

These are measurements on Bespin's RTX 3050 and capacity calculations
for the previous DigitalOcean configuration. There is no measured H200
runtime for this workload. The 32-turn run had different costs.

| Resource | Use |
|---|---|
| One H200, 143,771 MiB reported | Keep the lookup tables and several batches of inputs and route choices resident. A row uses four bytes for `centreRank × 11,520 + corner` and four for the winning route index. The edge pattern is shared by the group. |
| 24 vCPUs | Use ten threads for the next frontier, twelve for the previous audit and sticker replay, and two for CUDA submission and I/O. |
| 235 GiB usable host RAM | Hold the input tables, rank maps and active frontiers. The largest full three-label queue needs about 60 GiB for the host copy of its packed inputs. Replay one shape at a time. |
| 5 TB NVMe scratch | Keep ordered inputs, plans and remaining rows until replay and hashes pass. All three labels together need 257.14 GB before survivors. The runner budgets 385.85 GB including a worst-case survivor file and a small allowance for logs. Check the per-user quota too. |
| 720 GB boot NVMe | Keep toolchains, frozen reference data and small audit outputs separate from the working files. Export the evidence before release. |

The three labels together take **119.74 GiB** for device queues, leaving
20.66 GiB before lookup tables, CUDA overhead and buffers. The CUDA
program checks actual free memory after loading tables and keeps a
1 GiB reserve. The earlier 95.78 GiB panel experiment is a separate
configuration. Do not combine those allocations.

**Start with three shapes per batch.** The largest such queue in the
default order for all three labels is 31.22 GiB. That allows overlap
between preparation, CUDA and replay. An all-resident run would wait
for all fifteen inputs before starting. Increase the batch only when
the end-to-end time improves. With only one label, begin with a single
shape to establish the cost of the tail.

| First full cell on Bespin | Seconds |
|---|---:|
| Generate normalized input | 18.31 |
| Separate scalar input audit | 10.69 |
| CUDA process through depth two | 6.05 |
| CUDA process through depth seven | 225.49 |
| Replay through depth two, six CPU threads | about 49 |
| Replay through depth seven, six CPU threads | 69.42 |

The CUDA process times include loading and writing files. The two
runs used the same input. The standalone input audit overlapped the
longer pass. The batch runner also tabulates the per-depth histograms.
The 37-fold difference measures the two GPU processes on this cell.
It does not predict a 37-fold improvement for a complete proof.

A clean second two-step run took 87.90 seconds after compilation and
input hashing. This included 20.99 seconds for generation, 6.00 for CUDA,
10.09 for the scalar and histogram audit, and 49.21 for sticker replay.
The input, ordered trace and survivor files matched the first run
byte for byte. This single-cell test used six CPU workers per CPU stage.

## Reproduction

From the repository root with Python 3.10 or later and the pinned Lean
toolchain, run the offline checks and size two device configurations.

```sh
bash upper/check_long31.sh
python3 -B upper/long31_batch.py --plan --labels 17 21 23 --batch 3
python3 -B upper/long31_batch.py --plan --labels 17 21 23 --batch 15
```

The offline check verifies the evidence digests, reconstructs the
retained corner histogram, reconciles counts and witness lengths,
regenerates both Lean files and builds them. It does not rerun the
bulk searches. The large binary inputs are listed in
`upper/results/long31/long31-inputs.sha256` and
`long31-detours.sha256`. Prepare them using the existing 32-turn and
detour workflows. The small check kit omits those databases.

On a prepared Linux machine with CUDA, OpenMP and Rust, build
`anchors` and run in the data directory. Use a fresh scratch path for
each job. The default architecture is `sm_90`. Bespin used `sm_86`.

```sh
cargo build --release --locked --manifest-path upper/Cargo.toml --bin anchors
src="$PWD/upper"
cd data/upper
python3 -B "$src/long31_batch.py" --labels 23 --shapes 14 --through 2 --run /scratch/short
python3 -B "$src/long31_batch.py" --labels 23 --shapes 14 --through 7 --run /scratch/deep
python3 -B "$src/long31_prefix.py" /scratch/deep/s14.brf /scratch/deep/s14.brf.bin \
  /scratch/short/s14.brf.bin /scratch/short/s14.brf.end 2
```

The final comparison needs NumPy. Inspect `summary.json` and retain all
rows marked remaining. The runner emits a summary only after all
selected shapes pass their audits. Count calculations use complete
shape and label groups, never the sample. To regenerate the projection
and width tables, build `audit-lift` as described in `upper/audit_lift.rs`
and run `bash upper/run_long31.sh /scratch/widths` from the repository
root. The separate sample uses `run_long31_sample.sh`, then
`check_long31_gpu.sh` and `run_long31_rare.sh` from the data directory
with the same sample path. The latter uses the saved final proposal
unless `REDISCOVER=1` is set.

The next useful measurement is how often the two-step peak is below
the relevant cutoffs across the other cells. For the actual 31-turn
claim, any remaining corner needs a certified solution or a proof
that the start can take another route. A five-hour rental estimate
requires both that coverage argument and timings for the remaining work.
