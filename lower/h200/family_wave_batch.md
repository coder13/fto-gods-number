# Sharing a suffix search across 663 FTO families

Five families in the [fixed panel](results/global-return-gaps.tsv) now
have a checked solution of at most 23 turns for every legal corner
assignment. Their zero-based line indices are **62, 134, 197, 212 and 247**.
The [proof manifest](results/family-wave/batch/proofs.json) specifies
the full body keys. Each body fixes the edges and both sets of centres.
The 11,520 rows vary the corners. All five bodies have trivial stabilizers.

The panel records just the outstanding corner representatives for each
body under its stabilizer. The new search provided solutions for **3,729
of 34,507** representatives across 512 families. Of those solutions, 11
filled the last gaps in the five completed families. We used earlier
results for their other rows and verified all 57,600 rows afresh.
Deduplicating against the 11,879 canonical keys identified by the
[snapshot digest](results/family-wave/batch/bench.json) gives 11,884
complete families in that union. Check any later snapshot separately.

The remaining 30,778 representatives lack an answer from this experiment.
A miss gives no lower bound. This panel was selected for proximity to
previously solved families. It cannot predict throughput on unrelated
bodies or establish the diameter of FTO.

## Why we cannot scale this bank to all positions

Fix a canonical middle state and a prefix budget. Transport any successful
join into that state's frame. The conjugated prefix can be normalized
again by commuting opposite faces and merging adjacent equal faces.
Reversing one such prefix from the fixed middle state determines **one**
starting state up to symmetry. The 576 symmetry choices introduce no
extra factor in this count.

Count normal paths ending in each of the 16 moves. Initialize each
count to one at length one, then sum allowed predecessors for each next
move. Let B(d) include all lengths through d and the empty path. The
driver computes B(7) = 81,387,297. Even if every route were distinct,
the seven-turn bank could reach at most 2,094,177 × B(7) =
170,439,405,469,569 of the [654,336,112,126,691,174,304 state
orbits](results/symmetry-census.json), or **0.0000261%**.

Even granting a separate middle state per original solution for each
budget from zero through twelve, the upper limit is 16,680,960 times
the sum of B(0) through B(12), or 531,412,372,673,271,982,080 orbits.
That falls short even before overlap. Extending only the prefix depth
to twelve cannot prove universal coverage with this archive and one
middle state per row per depth. The calculation does not restrict
other sources of suffixes or methods that certify sets of middle states.

## Timings and controls

All times are seconds on an Apple Silicon CPU. Each search includes model
setup, building the index, any filters and emitting receipts. The program
uses two threads during setup and one for the traversal. It shares the
index across families in sequence and the traversal across corner rows
within each family. The runs measured here require no GPU.

| Input | Baseline | New search | Identical solutions |
|---|---:|---:|---:|
| First 12 families, 809 gaps, four turns | 3.475 | 3.400 | 4 |
| First 12 families, all 138,240 rows, five turns | 4.656 | 3.831 | 135,180 |
| 48 families with 1–9 gaps, 190 requests, seven turns | 97.684 | 19.101 | 28 |

All three pairs returned identical sorted receipts, including source
paths and symmetry choices. In the first pair, sharing the traversal
reduced prefix visits from 30,444,275 to 451,980. Setup dominated both
runs. In the second, choosing the cheaper direction at each match replaced
110,632,728 forward corner probes with 7,186 forward and 144,235 reverse
checks. In the third, adding reverse filters and adaptive matching reduced
3,723,188,810 visits to 67,824,103. One filter took 26.011 seconds.
An additional adaptive run without filters (`plain7`) took 142.29
seconds alongside other CPU tests. It serves as a correctness control.
All four seven-turn variants had exactly 242,754 matching bodies counted
with multiplicity. The **5.11×** ratio includes setup and excludes later proof
checking. The [measurements](results/family-wave/batch/bench.json) retain
the counters and receipt hashes.

On the full panel the seven-turn pass took **94.79 seconds** including
15.07 seconds of setup and filters. A repeat alongside other CPU tests
took 134.39 seconds with identical counters. A separate reconstruction of the
combined results, independent checks and five Lean proofs took **37.45
seconds**. These timings exclude compilation and preparing the original
input archive. The shorter comparisons supplied 45 solutions at four
turns, 456 at five, 460 at five after simplification and 1,697 at six.
The seven-turn pass alone covered all the same requests as the union.
The chosen solutions differ for 63 of the 3,729 requests. The stored
bundle uses the shortest returned solution, breaking ties lexicographically.

A separate control ignored the gap lists and requested all 7,637,760
rows at five turns. The search took 15.92 seconds and returned 7,580,441
solutions. A [separate verifier](family_wave_batch_audit.cpp) took
16.72 seconds to reconstruct every match, checking the 60-site and
72-sticker models. Families ranged from 4,121 to 11,519 supplied rows.
Even with 99.25% coverage, this control completed **zero** families.

## How the search works

1. Start with 1,448 archived ledgers containing 16,680,960 solutions.
   For a prefix budget of `d` and solution length `L`, execute the first
   `max(0, L + d − 23)` moves. The remaining suffix costs at most
   `23 − d`. Optionally simplify repeated faces across commuting opposite
   turns before splitting.
2. Normalize the middle state under the 576 symmetries. Minimize centres
   and then corners across all ties for the normalized edges. Keep one
   source per full normalized state. At seven turns this gives 2,094,177
   states on 1,832,280 distinct bodies. A single solution per state
   suffices for this forward coverage test. The resulting bank cannot
   be used to count distinct inverse endpoints.
3. Traverse each body's prefixes once, testing the current body before
   descending. At an exact body match either advance the outstanding
   corners or pull the stored corners back along the inverse prefix,
   considering every tied transport that matches the centres. Each
   transport and prefix permutes the corner rows, so a stored corner
   identifies one input corner per matching transport.
4. To prune the last two turns, step backwards from every stored body.
   Insert the returning turn in a 16-bit mask in every tied edge frame
   of each predecessor. Do this for both one and two steps. With two
   moves left take the union of both masks, since a shorter path is
   allowed. The two arrays cost 128 and 512 MiB. Hash collisions can
   add moves to test. An exact comparison is still required.
5. If the query after the prefix maps to the same state as the archived
   midpoint, transport the archived suffix back to the query frame.
   Replay the result in both puzzle models. The Lean proof for each
   completed family checks the final ledger directly, independently of
   the search filters, archive and symmetry selection.

For a fixed archive and simplification rule, increasing the prefix
budget by one advances each archived split by zero or one move. In
the latter case append that move in the query frame to the old prefix.
Commuting opposite turns and merging equal faces restore normal form
without increasing length. This explains the nesting of possible hits
under a fixed rule. The comparison with unsimplified passes is empirical.

## Reproduce

From the repository root, using the pinned Lean toolchain and Python 3.10+
with the project's dependencies installed, run

```sh
cd lean
lake build Fto.Lower.GlobalRadius
lake env python3 -B ../lower/h200/family_wave_batch.py
```

This reads the [compressed solutions · local file](../../docs/research/local-data.tsv#L26)
and five ledgers, checks hashes, replays solutions, regenerates each Lean
theorem and checks its kernel proof and axiom list. Supply `--prior FILE`
for a comparison against a list of canonical body keys, one per line.
No large source archive is required for this replay.

For a fresh search, give a new output directory. The last command runs
the controls as well, including the bulk replay. Allow several GB of
scratch space. Both commands below start from the same `lean` directory.

```sh
lake env python3 -B ../lower/h200/family_wave_batch.py --run ../data/wave-seven --seven-only
lake env python3 -B ../lower/h200/family_wave_batch.py --run ../data/wave-controls --compare
```

To reuse an existing source, add `--archive DIR` where `DIR/complete.txt`
has the pinned digest. Without that option the driver rebuilds the archive
from the original feed. Omitting both `--compare` and `--seven-only`
reproduces the stored five-pass selection without the controls. For the
original four- and five-turn sparse timings the matcher only looked
forward. The reproduction driver uses adaptive matching for these passes
and retains separate forward controls. Compare the resulting
`proofs/proofs.json` against the stored manifest. Compressed file bytes
can vary across platforms, so the manifest hashes the uncompressed data.
