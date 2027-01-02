# Lower-bound family search

The original run uses commit db6d674. Use that checkout for the original
receipts because the plans pin the source files. The newer engine also
supports multiple first-turn orbits. Use a separate directory per run.

From the repo root, after the tests in ATTEMPT.md, run

```sh
u=lower/h200
bash "$u/build.sh" gpu
python3 -B "$u/lifts.py" 8 > data/extra8
python3 -B "$u/fixed_rows.py" data/extra8 > data/fixed
python3 -B "$u/fixed_starts.py" data/extra8 data/fixed > data/starts
python3 -Bu "$u/fleet.py" data/r2 38 102 296 342 1107 1243 1248 1252 1254 1262 \
  --extra data/extra8 --engine data/lower-gpu/engine-gpu >fleet.log 2>&1
echo $? >fleet.rc
python3 -B "$u/fleet_audit.py" data/r2 fleet.log
```

The first 31 indices refer to axis.catalog(). The following 1,344 are
numbered by file order starting at 31. Preserve the file with the evidence.
The order-24 stabilizers have two orbits of first moves. Their opening
reduction is in orbit_prefix.py. Shard zero always includes shorter hits.
A candidate with a missing corner needs review of the plan, opening coverage,
all required shards and search correctness. No timeout, partial audit or
heuristic failure certifies absence. A verified solution eliminates its
starting position regardless of search completeness.

The optional CPU screen prioritizes corners fixed by the whole stabilizer.
Run fixed_screen.sh from the scratch directory containing starts, anchors,
ranks.bin and words.bin. See build_screen.sh for the solver build. Pass the
extra8 file, input starts and output solutions to fixed_verify.py. It emits
unresolved starts only after checking all supplied words.

## Depth-22 comparison

On axis family 23, shards 60 through 93 yielded 1,129 hits and the same
927 distinct (shard, corner) pairs on both machines. Excluding initialization
and the first shard, the next 33 took 92.891 s on Bespin (RTX 3050, radius
10, batch 8192) and 1.124 s on the H200 (radius 11, batch 65536).
The 82.64x ratio includes algorithmic savings from the larger index.
Recompute using matched.py with the two plan directories, corresponding
logs, and the half-open interval 60 94. Use the first family in each log.

## Reuse on deeper searches

[The family index](results/ledger/index.tsv) lists complete positive coverage.
From the repository root, recheck every word against the native and
physical sticker models with

```sh
python3 -B lower/h200/ledger.py lower/h200/results/ledger --workers 4
```

Each gzip file contains a header with the 36-byte noncorner body, followed
by one native hexadecimal solution per corner in lexicographic order on
the 24-byte corner row. A dash means zero moves. The orbit checksum is
SHA-256 of the lexicographically least body under all 576 group actions.
For a new family, compare canonical bodies with the recorded ones before
skipping it. Reuse applies to regular interchangeable centres, outer turns
and the twelve solved frames. A maximum witness length is an upper bound
on every row in the family. It does not imply optimality.

The ledger omits partial searches. To rebuild from saved physical TSV
files, use a fresh output directory, pass the catalogue via `--extra`
and list the run directories under `--runs`. Indices 0 to 30 come from
axis.catalog(). Additional indices start at 31 in the saved catalogue.
Do not infer coverage from an index number alone.

## Fixed-corner screen

The [fixed-row archive · local file](../../docs/research/local-data.tsv#L314) contains explicit solutions
of at most 25 turns for 14,388 positions from 1,344 additional families.
These are just the corner rows fixed by every symmetry of the corresponding
body. A 24- or 25-turn solution still leaves a possible distance of 24.
The screen cannot certify a lower bound, including on an empty result.
To check these words against both representations from the repository root

```sh
d=$(mktemp -d)
tar xzf lower/h200/results/fixed25.tar.gz -C "$d"
python3 -B lower/h200/fixed_verify.py "$d/extra8" "$d/starts" "$d/solved25.tsv" 25
```

## More opening reductions

For additional families use `--tight` with `fleet.py`. The checker
enumerates all 16-way words through length four using 72-site geometric
permutations. It keeps the least word producing each site permutation
up to symmetries of the starting body, and shard zero for shorter hits.
It checks that the retained set is a subset of the earlier native queue.
The independent positive audit accepts `--mode tight` to require every
retained receipt. It never treats a missing solution as proof of absence.

The H200 worker also accepts `--merge`. Before sending results to Python,
it groups terminal hits by the inverse corner row and keeps the shortest,
then lexicographically first word per row, with the raw multiplicity.
The Python worker replays each representative. The comparison script
`compare_fleet.py` checks overlapping results including hit counts and
chosen words. With the original and merged workers on family 3, 213
overlapping shards agreed on all 1,491,003 hits by count and on 148,942
corner-shard witnesses. These took 104.631 and 15.640 seconds respectively.

## Moving from a large GPU to a smaller one

The [catalogue · local file](../../docs/research/local-data.tsv#L704) has 1,407 additional bodies,
numbered from 31. It contains the original 1,344, one additional body and
62 order-12 bodies. Including the first 31 makes 1,438 families in this
experiment. They cover only a subset of FTO. Even finding short solutions
for every member of every family would leave the global upper bound open.

In a fresh checkout the rental trial can be prepared as follows.

```sh
u=lower/h200
gzip -dc "$u/results/pilot24/catalogue.gz" >catalogue
cp "$u/results/pilot24/reference.json" .
patch -p1 < "$u/singleton-hash.patch"
bash "$u/price_trial.sh" 0.27
```

The extracted trial kit already has the catalogue, reference and patch.
Run just the last command with the actual USD hourly compute price. This
uses a radius-10 index and needs a CUDA development environment with
at least 17,500 MiB of free device memory. It checks the first four
families of the H200 pilot on 96 matching depth-22 shards. It checks
the exact supplied words and raw hit counts. The comparison separates
index setup from the steady rate. It cannot predict depth-23 performance
or the cost of a complete proof.

The broad screen used `--sample 24 --sample-depth 22`, followed by smaller
depth-23 samples. These are uniformly spread opening probes. A previously
unseen prefix can still solve a row. For a depth-first search on an 8 GiB
RTX 3050, start from a clean directory containing both pilot archives
extracted in order. Use the same pilot directory for search and audit.

```sh
u=lower/h200
GPU_ARCH=sm_86 bash "$u/build.sh" compact
python3 -Bu "$u/fleet.py" data/dfs $(cut -d' ' -f1-2 final/jobs) \
  --extra catalogue --seed data/pilot --radius 10 --batch 8192 --tight \
  --merge --engine data/lower-gpu/engine-compact --seconds 43200 >dfs.log 2>&1
echo $? >dfs.rc
python3 -Bu "$u/fleet_audit.py" data/dfs dfs.log --seed data/pilot
```

Each seed word is replayed against its exact starting body and depth.
Sampled openings move to the back of the queue. If a row survives, every
required opening is still searched on the new machine. When the union of
the 22- and 23-turn solutions covers every row, the auditor checks the
two depths separately and replays their union on physical stickers.
Only complete verified families go into the ledger. The logs distinguish
early positive coverage from exhaustion, a time limit and a review request.

`rank_pilots.py rank final` replays the pilot receipts and builds a queue.
The input directory includes the ledger index, the catalogue, the two
fixed-row screens, their shorter physical solutions and a link named
`seed` to the pilot directory. The ranking favors families with many
remaining fixed rows. It gives extra weight to rows that survived the
first capped 25-turn probe, then favors lower depth-22 sample coverage.
`recover_screen.py` can revisit likely successes whose output remained
buffered at a cutoff. `join_screen.py` checks each recovered word in both
models. An absent line in a log carries no proof weight.

### Resuming the ranked queue

The combined handoff is ready to extract as a single directory. The CUDA
source in that bundle already includes the singleton optimization. From
that directory the compact worker can run the ranked jobs as follows.

```sh
GPU_ARCH=sm_86 bash lower/h200/build.sh compact
python3 -Bu lower/h200/continue_dfs.py . work \
  --engine data/lower-gpu/engine-compact --seconds 43200 --reserve-mib 1024 \
  --prior bespin/solved1120
```

The time allowance applies to scheduling search work. A running shard or
an audit can take longer. For rented machines also use an external time
limit. The reserve is checked every 24 scheduled shards. Use the same
work directory on restart. Add `--prior path/to/ledger` to skip a family
only after independently replaying the supplied ledger and matching its
body. The controller stops on a search error, review request, time limit
or disk reserve. It retains all receipts. In particular a review request
does not establish that 23 moves are impossible.

### H200 handoff results

The [ranked snapshot](results/pilot24/queue.tsv) freezes the experiment
when 81 families had [complete positive evidence](results/pilot24/index-at-handoff.tsv).
Of the 1,357 families left, 1,255 received 24 depth-22 probes, one received
15 probes and 101 received none. A second pass tested four depth-23
openings in each of 311 selected families. The two pilot passes together
covered 7,875,890 corner rows within those families, counting a row only
once within each family. They do not count the earlier, longer partial
searches handed to the first two compact jobs.

The [fixed-row shortlist · local file](../../docs/research/local-data.tsv#L707) retains 7,898
starts, including 3,268 with a supplied 24-turn solution. These counts
describe available solutions at handoff. A timeout is never an exclusion.
Of the CPU follow-up words, 219 came from revisiting the earlier 1,292
hard cases and 713 from revisiting the 4,220 other selected 24-turn
starts. The latter run was interrupted. Each retained word was replayed.

After that snapshot the RTX 3050 completed family 1120. It began with
1,011 saved H200 shards covering 11,515 positions. Another 529 shards
on the RTX 3050 supplied the remaining five. All 11,520 solutions were
checked physically and have length at most 22. This is why the current
ledger can contain families still listed in the historical queue.

### Reusing solution fragments on the CPU

The optional `rewrite.cpp` experiment looks for a second word with the
same edge permutation as a short interval in a known solution. It checks
that the replacement gives the same centre colours at the end of that
interval. The corner action may change. Inverse replay from the original
goal gives the new starting corner row. `rewrite.py` checks each proposed
word against the native and 72-sticker models. This only finds solutions.
The width, seed choice and output limit make it unsuitable for exclusions.

From the repository root, with `handoff` pointing to the extracted pilots,
run the following in a fresh output directory.

```sh
u=lower/h200
mkdir -p data
c++ -O3 -std=c++17 -Wall -Wextra "$u/rewrite.cpp" -o data/rewrite
python3 -B "$u/rewrite.py" data/rewrite "$handoff/catalogue" 1245 1157 1177 1113 \
  --width 6 --seed "$handoff/data/pilot" --dest data/edits
for i in 1245 1157 1177 1113; do
  python3 -B "$u/audit_rows.py" "$handoff/data/pilot/axis$i.22" \
    --mode partial --output "data/edits/$i.22.tsv"
  python3 -B "$u/audit_rows.py" "$handoff/data/pilot/axis$i.23" \
    --mode partial --extra "data/edits/axis$i.tsv" --output "data/edits/$i.23.tsv"
  cut -f1 "data/edits/$i.22.tsv" "data/edits/$i.23.tsv" | sort -u | wc -l
done
```

The six-turn dictionary contained 6,295,329 words. These are the unions
after physically checking the symmetry images of the [56 direct additions](results/rewrite).

| Family | Pilot coverage | With rewrites | Added |
|---:|---:|---:|---:|
| 1245 | 5,545 | 5,609 | 64 |
| 1157 | 6,855 | 6,951 | 96 |
| 1177 | 7,374 | 7,522 | 148 |
| 1113 | 7,410 | 7,514 | 104 |

None of the 412 additions retired a fixed corner on the priority list.
At a separate checkpoint with 12 rows remaining in family 1408, no
replacement reached any of those 12. The queue still uses the original
pilots and does not rely on these extra solutions.
