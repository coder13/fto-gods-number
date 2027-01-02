# A four-hour lower-bound experiment

**Do not rent for the original mixed body.** Every one of its 11,520
corners has a verified solution through 23. See the [solution audit](results/candidates/README.md).

The launcher now requires a body index. Check current coverage before
renting. A legal row with no solution through 23 in any of the twelve
solved frames would imply a lower bound of 24 after verifying the exclusion.
The following example selects catalogue body 21. Body 6 is the other
prepared alternative. Both have 48 symmetries. The Lean theorem for the
original mixed body does not automatically cover either alternative.

## Run

Use an otherwise idle 141 GB H200, a CUDA development environment with
nvcc supporting sm_90, Python 3.10+, Bash and GNU timeout. From the root
of the project or the unpacked worker kit run

```sh
bash lower/h200/attempt.sh data/lower-gpu/axis21 21
```

The path must be fresh. Keep the entire job directory, its sibling log,
the executable and the input sources. The log contains the final JSON
summary if the worker finished. Exit 2 from the campaign means the
budget check stopped a partial search. The shell deadline is 3 h 40 min
from script start including compilation and tests, with a 30 second
kill grace period. This **does not destroy a droplet or stop billing**.
Provisioning, copying results and deleting the instance take additional
time. Do not start late in an existing rental without adjusting the
outer deadline.

The script runs the CUDA regression suite, checks the fast edge index,
builds the radius-11 reverse filters once, then samples 24 of the 726
required four-turn shards spread through the ordered list. It charges the first shard and startup to
elapsed time and estimates the remaining cost from the other shards.
It pauses the campaign if elapsed time plus 1.25 times the projected
remaining search exceeds 12,600 seconds. It rechecks the estimate every
48 shards and checks the time after each shard. Long individual shards
and construction are subject to the outer deadline. A full set of
positive witnesses ends the search early. Only the collector after a
complete shard set can report missing rows.

To resume within a fresh time allowance, use the same executable, job
directory and exact sources. Reverse construction runs again.

```sh
timeout --kill-after=30s 13200s python3 -B lower/h200/campaign.py \
  data/lower-gpu/axis21 --canonical --engine data/lower-gpu/engine-gpu
```

## H200 device memory

Use a single visible GPU at device zero. The launcher checks free memory
before compiling. At 141,000 MiB free or higher it chooses the large
profile. Otherwise it chooses the smaller profile. The CUDA worker
checks available memory again after the index allocation, reserves at
least 1 GiB beyond the calculated allocations and reports actual usage.
Resume with the same binary because the layout changes probe outcomes.

| Allocation at depth 23, batch 65,536 | MiB |
|---|---:|
| Radius 11 filter | 122,880 |
| Smaller filters | 13,930 |
| Frontiers and hit buffers | 1,200 |
| Edge index and model, approximately | 919 |
| Total, approximately | 138,929 |

The previous rental reported 143,771 MiB total. This layout aims to use
96.6% before runtime overhead. The smaller profile uses 10,240 MiB less.
A larger filter reduces accidental matches. It does not reduce the number
of first probes or guarantee shorter wall time. No H200 run of this
lower-bound kernel has yet been measured. The 24 vCPUs, 240 GB host RAM
and 5 TB scratch are separate resources. Keep job directories on persistent
or scratch storage outside a quota-limited temporary filesystem and copy
the receipts off the machine before terminating it.

## Historical mixed-body experiment

The twelve edges are sent to their opposite edges. The three centres of
each face have three different colours. This avoids the immediate solved
body while retaining the 48 symmetries of a solved body. Conjugates of
three short sequences applied repeatedly implement three-cycles on an
edge or centre orbit. The constructor verifies the resulting noncorner
sites by replay. The corner-only group in [model.py](model.py) supplies
all 11,520 legal corner arrangements, including a scramble for a missing row.

The first turn can always be mapped to 0. After shortest-word normalization
no same-face second turn is necessary. The remaining ordered pairs have
representatives (0, m) for m in 1, 3, 7, 9, 11, 15. The third turn is
unrestricted because the change of frame can reverse the ordering of
opposite faces. Normalize only the suffix after the pair. Every hit must
be expanded under the stabilizer of the original body.

| Forward search | Length-12 prefixes before the first filter |
|---|---:|
| Ordinary | 27,119,666,184,192 |
| One starting turn | 2,097,713,479,680 |
| Six starting pairs | 973,552,214,016 |
| Audited four-turn openings | 566,449,251,840 |

The six-pair count is six times the number of normal words of length ten.
The final count sums the legal eight-turn extensions of each retained
four-turn prefix. Run `python3 -B lower/h200/prefix23.py` to compare
three, four and five turns. Four turns save 41.82% of the six-pair
work at the first filter. Five save only another 0.26 percentage points.

To justify the extra pruning, choose a shortest solving word across
the entire orbit of a given corner row under the body stabilizer.
Break ties lexicographically by face, then direction. The word begins
with move zero by transitivity and is normal throughout, since equal
faces combine and out-of-order commuting faces swap. If applying a
stabilizer to the whole word permits an earlier or shorter replacement
of its first four moves, we contradict this choice. The replacement
need only give the same permutation on all 60 sites. Its join to the
remaining suffix need not be normal for the contradiction.

The audit in `prefix23.checked` enumerates every first-zero word up
to length four, including non-normal words, and indexes exact site
permutations. Every discarded length-four prefix has a strictly better
replacement, directly or after conjugation. Shard zero includes all
short solutions from the pair search. Use the canonical campaign for
collection because ordinary collection expects all 1,248 receipts.
This extra reduction is checked in Python and is outside the current
Lean theorem.

Reverse construction, shorter prefixes,
filter positives and replay are additional work. No H200 timing was
measured for this worker. The upper-bound sieve measures a different
kernel. As an example, with 30 minutes already spent, the 25% reserve
allows about 12.3 seconds per remaining shard after the first 24.
The actual decision uses observed elapsed seconds.

## Verification

In the full repository, regenerate and check the concrete pair proof.

```sh
python3 -B lower/h200/pair_proof.py | cmp - lean/Fto/Lower/Mixed.lean
python3 -B lower/h200/singletons.py | cmp - lean/Fto/Lower/Singletons.lean
(cd lean && lake build Fto.Lower.Singletons)
```

Lean checks the 48 actions fix this exact body, all admissible pairs
map into the six trees, and zero and one turn cannot solve this body.
The theorem `Fto.Lower.Mixed.exclude` still needs safe filters, exhaustive
trees, a legal witness and a missing corner after symmetry expansion.
Worker receipts do not automatically discharge those premises. Keep a
successful run for independent verification before announcing a bound.

For a smaller test use the commands below after building the GPU binary
as in [the worker guide](README.md). The 3050 tests used sm_86 and
a batch size of 65,536. The fast edge map and radius-nine filters fit
in 8 GB. The production filters require about 134 GiB plus buffers on the large profile.

```sh
set -eu
u=lower/h200
e=data/lower-gpu/engine-gpu
b=$(python3 -B "$u/symmetric.py")
for spec in 'first 19 32' 'pairs 19 24 --pair' 'deeper 20 96 --pair'; do
  set -- $spec
  job=data/lower-gpu/$1
  python3 -B "$u/run.py" init "$job" --engine "$e" --base "$b" --orbit \
    --depth "$2" --shards "$3" --radius 9 --split 5 --batch 65536 ${4:-}
  python3 -B "$u/run.py" work "$job" --engine "$e"
  python3 -B "$u/run.py" collect "$job"
done
python3 -B "$u/compare.py" data/lower-gpu/{first,pairs,deeper}
```

## Bespin results

On the RTX 3050, the first-turn depth-19 job ran in 61.7 seconds and the
six-pair job in 43.1 seconds. Both covered exactly the same 288 corner
rows. A 48-shard campaign with a different order confirmed that set.
At depth 20 the six-pair search completed 96 shards in 251.7 seconds.
It recovered the 288 and found another 1,836, leaving 9,396 of 11,520
without a solution through 20. The results concern one body. These are
not estimates of how many rows survive through 23.

The first filter at depth 20 had 75,304,525,824 probes. The production
plan increases that count by about 12.9 times. Simple proportional scaling
gives about 54 minutes at the measured rate, but radius 11 replaces
radius 9 and changes both construction cost and the number of descendants.
Use the production pilot before trusting any runtime projection.

The reverse build starts at a solved frame regardless of the search
body. Its 48 frame-preserving symmetries give the same least-word argument.
The engine keeps the empty word, move zero, six pairs and 56 triples,
then all normal continuations respecting the last turn of each triple.
This reduces the radius-eleven total from 81,617,674,952 to 47,610,310,392
words. These counts include each word once even if it enters multiple
filters. The reduction preserves coverage modulo symmetry. It does not
predict a reduction in the false positive rate.

The startup audit checks the triple masks, enumerates all site permutations
through four moves up to symmetry, and compares the CPU filter with every
nonempty raw path through depth four from all twelve frames. Deeper layers
rely on the shortest-word argument, invariance of the key and correct
execution of the CUDA code. The Lean pair theorem alone does not certify
the new triple pruning.

The first benchmark runs below used the earlier reverse build.

The full repository includes [the comparison log](results/compare.log)
and [archived test receipts · local file](../../docs/research/local-data.tsv#L15). To replay positive
hits and compare the covered rows, extract the archive into a fresh
directory and pass the extracted directories to compare.py in this order:
data/mixed, data/pair19, final/data/latest and data/pair20. The archive
includes development plans from before the time controller was added.
Comparison verifies the receipt checksums and positive paths. It does
not resume those plans or certify the negative part of the search.

## Screening before renting

The compact worker uses 768 MiB and 4,608 MiB at radii nine and ten.
It uses eight probes in the outer filter and sixteen in all the others.
It does not support radius eleven. More false positives may survive,
which increases work. Every inserted key must still pass the same test.
With CUDA for sm_86 and at least 7.5 GiB of free device memory, run
the following from the repository root.

```sh
set -eu
u=lower/h200
bash "$u/build.sh" compact
b=$(python3 -B "$u/symmetric.py")
e=data/lower-gpu/engine-compact
for d in 21 22; do
  n=192
  if [ "$d" = 22 ]; then n=1536; fi
  p=data/lower-gpu/compact$d
  python3 -B "$u/run.py" init "$p" --engine "$e" --base "$b" --orbit --pair \
    --depth "$d" --shards "$n" --radius 10 --split 5 --batch 32768 --fast
  timeout --kill-after=30s 13200s python3 -B "$u/campaign.py" "$p" --engine "$e"
done
python3 -B "$u/screen.py" data/lower-gpu/compact21 data/lower-gpu/compact22
```

The screen counts whole corner orbits eliminated by replayable solutions.
It can run on partial jobs. If all 286 orbits have short solutions, skip
the H200 run for this body. Two orbits contain just one row each.
Lean checks legal scrambles and invariance under the body stabilizer for
both, with a direct conditional exclusion theorem. Those facts imply no
distance by themselves. See [the Lean log](results/single.log).

### Extra reverse-filter test

Run `python3 -B lower/h200/pair_test.py data/lower-gpu/engine-cpu`
after a CPU build. This enumerates all ordered reverse pairs on every
solved frame, adds a deterministic third turn and requires a successful
replay in the full 60-site model. Every one of the 3,072 examples passed
on Bespin. There can be shorter solutions to these test cases. The test
does not require one particular solution or establish completeness on
larger inputs.

### Depth-21 result on the RTX 3050

With the compact radius-ten filter and the original reverse enumeration,
192 shards completed in 301.52 seconds. Of 11,520 rows, 10,479 had
solutions within 21. Of these, 288 were covered at 19, 1,836 more at
20 and 8,355 more at 21. The exact earlier sets matched. The remaining
1,041 rows occupy 42 stabilizer orbits, including one singleton.
This is a screening result and does not raise the record.

[Comparison](results/compare21.log) and [orbit counts](results/screen.log)
are backed by the [depth-21 receipts · local file](../../docs/research/local-data.tsv#L13), including
the earlier engine source. To check the comparison in the full repository,
extract both results archives together into a fresh directory and pass
the extracted data/mixed, data/pair20 and final/data/d21 directories to
compare.py. The four-hour worker uses the audited triple reverse build.

### Optional search for short solutions before renting

A candidate can be ruled out as soon as someone produces a valid solution
through 23 turns. This check needs the full repository. It uses a separate
build of the anchor solver, leaving the upper-bound sources unchanged.
The first run tested 15 remaining symmetry representatives. Four solutions
were found, two at 22 and two at 23. The results are specific to this
checkpoint. Solutions can overlap with those found later by the GPU.

To replay the saved words, run from the repository root.

```sh
u=lower/h200
r=$u/results/probe23
python3 -B "$u/positive.py" --verify "$r/selected" "$r/found.tsv"
```

For a fresh probe use the original depth-16 ORW1 file and ranks.bin in
data/upper. The two job directories can be partial. Use the solver's own
frame and face conventions in the TSV. Do not copy physical notation
directly into the native worker.

```sh
set -eu
root=$PWD
u=$root/lower/h200
bash "$u/build_screen.sh"
python3 -B "$u/positive.py" data/lower-gpu/compact21 data/lower-gpu/compact22 > data/lower-screen/starts
cd data/upper
out=$root/data/lower-screen
if test -s "$out/starts"; then
  "$out/target/release/anchors" --probe31 trace16/words.bin --all-file "$out/starts" \\
    23 12 300000 flex > "$out/solutions.tsv"
  python3 -B "$u/positive.py" --verify "$out/starts" "$out/solutions.tsv"
  python3 -B "$u/positive.py" ../lower-gpu/compact21 ../lower-gpu/compact22 \\
    --extra "$out/starts" "$out/solutions.tsv" > "$out/remaining"
fi
```

The exporter constructs a scramble for each native representative,
applies that scramble in the geometric 72-sticker model and checks the
projection back to the native 60 sites. Each returned word must solve
the given start in both models. Extra hits are used only for candidate
selection. They never authorize skipping a shard for a negative claim.
An empty list of hits is inconclusive.

### Before renting an H200

Run from the full repository with the compact binary and previous search
directories. The second CPU probe used entrance depth 13 and cap 3000000.
Its two words replay in 22 and 23 turns. Verify both saved probe batches
and sample 48 distinct prefixes per opening pair on the smaller GPU.

```sh
u=lower/h200
r=$u/results/probe23
e=data/lower-gpu/engine-compact
d=data/lower-gpu/pilot23
python3 -B "$u/run.py" init "$d" --engine "$e" --base "$(python3 -B "$u/symmetric.py")" \
  --orbit --pair --depth 23 --radius 10 --split 5 --shards 16128 --batch 32768 --fast
timeout --kill-after=15s 1500s python3 -B "$u/pilot23.py" "$d" --engine "$e" \
  --prior data/lower-gpu/compact21 data/lower-gpu/compact22 \
  --extra "$r/selected" "$r/found.tsv" --extra "$r/selected3" "$r/deeper.tsv"
```

Repeat only the timeout command to resume. A completed sample covers
288/16128 prefixes. Zero remaining groups rules out this body for ≥24.
Any survivors still need an exhaustive search. Never merge pilot
receipts into the radius-11 campaign.

The optional singleton-hash.patch evaluates the centre hash in four
chunks when the edge stabilizer is trivial. Apply with git apply in a
separate checkout before creating a new plan. It passed the fast CPU
differential test and compiled for sm_90. GPU speedup is unmeasured,
so the default campaign still uses the original kernel.

### Unmetered compact fallback

For an 8 GiB sm_86 GPU, run this only after shorter searches still
leave a candidate. Use a fresh directory. The compact run has a separate
budget and never changes the H200 timeout.

```sh
u=lower/h200
e=data/lower-gpu/engine-compact
d=data/lower-gpu/full23
bash "$u/build.sh" compact
python3 -B "$u/reverse23.py"
python3 -B "$u/test.py" "$e" --fast
python3 -B "$u/run.py" init "$d" --engine "$e" --base "$(python3 -B "$u/symmetric.py")" \
  --orbit --pair --depth 23 --radius 10 --split 4 --shards 1248 --batch 32768 --fast
timeout --kill-after=30s 57600s python3 -B "$u/campaign.py" "$d" --engine "$e" \
  --canonical --local-compact --seconds 57000
```

The 726 audited openings have 7,323,171,047,424 length-13 extensions.
Optionally append `--prior` followed by matching earlier job directories
to the campaign command. Replayed hits can trigger an early stop if
every corner has a solution. They cannot replace any required shard.
A complete run must recover all prior hits up to the body stabilizer.
To resume, repeat the timeout command with the original binary and
unchanged sources. A reported missing row still needs independent review.

### Audit the covered rows

From a full checkout, run the following after a canonical campaign.

```sh
python3 -B lower/h200/audit_rows.py data/lower-gpu/mixed23 --mode canonical --output physical.tsv
```

Use `--mode partial` during a search, or `--mode all` for an older full
six-pair run. The verifier enumerates the corner projection directly
by all sixteen moves and checks agreement with the corner-only generator
construction. For each covered row it constructs an actual solution,
including the turn renaming under the symmetry taking the recorded row
to that row. It reconstructs the physical start from the solved endpoint,
checks the native projection and replays all 72 stickers. Output columns
are the corner key, sticker string and a space-separated solution. The
output path must be new. This verifies positive solutions only. A complete
list of required receipts still does not rule out omissions within the GPU
search.

## Completed compact depth 22

The RTX 3050 worker finished 1,536 shards in 3,129 seconds on its
internal clock. There were 8,991 directly reported corner rows. After
symmetry expansion 11,516 of 11,520 rows had a verified solution.
The four remaining rows are the size-one and first size-three orbits
in results/candidates/targets24. This result leaves a lower-bound
target of 24 open. It does not exclude any length-23 solution.

The archive results/compact22.tar.gz contains receipts, the plan, the
log, collector output and historical sources. Its SHA-256 is
`7db2c20fcaa8b3f8cbe81cf3b4469558c2df07ddfda5070f7e9dc750134a0200`.
Extract into an empty directory because the engine has since changed.
From the full checkout, replay the reported positive coverage with

```sh
dir=$(mktemp -d)
tar xzf lower/h200/results/compact22.tar.gz -C "$dir"
python3 -B lower/h200/audit_rows.py "$dir/data/d22" --mode all
```

The audit is independent of the worker's symmetry expansion for its
physical replays. It does not repeat the negative GPU search.
