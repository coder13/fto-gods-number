# Reproducing the upper-bound work

## Checking the final 32-turn result

For a quick check, start at the repository root with Python 3.10+ and Lean
4.37.1. Run Python with assertions enabled. These commands need no GPU or
external solver tables.

```sh
shasum -a 256 -c upper/results/run32/SHA256SUMS
python3 -B upper/reconcile32.py
(cd lean && lake build Fto.Run32)
```

On Linux, `sha256sum -c` also works. Compare the Python output with
[the receipt](results/run32/reconcile-final.log). The script checks all
766 block and 97 group tallies against the raw digest list, checks the
deferred IDs against the formal list, reconstructs 112,691 occurrences
from 110,361 starts and 2,330 repeated indices, and matches every native
word, start and frame to the unpacked Lean pages. The Lean build checks
[the conditional theorem](../lean/Fto/Run32.lean) and the individual words.
Neither check regenerates the large raw data.

The checksum list covers the compact evidence and the 345 Lean sources
imported by or including Fto.Run32. [Archive digests](results/run32/archives.sha256)
identify separately retained run artifacts. The large raw archives are
outside Git. The guides below give the stages for rebuilding their inputs.
For the final job, see [the H200 procedure](#complete-rank-ten-run-on-one-h200).
The original job ran the stages individually. The combined launcher has
not been tested on a second empty machine.

## Earlier builds and computational inputs

Start in the repository root. The Lean proofs need no GPU, Rust, solver
tables or external certificate files.

```sh
(cd lean && LEAN_NUM_THREADS=2 lake build)
```

For the computational results, use Rust with Cargo, Python 3.10+, C++17
and a CUDA GPU with about 7 GiB free for the single GPU step. These examples
assume a little-endian 64-bit machine. Use an empty scratch directory for a
fresh run and keep the original exception cache separate from the extended
run until the original certificates are exported.

```sh
set -eu
root="$PWD"
mkdir -p data/upper
u="$root/upper"
bin="$u/target/release"
cargo build --release --locked --manifest-path "$u/Cargo.toml"
cd data/upper
for name in analyze hitting optimize; do
    c++ -O3 -std=c++17 "$u/$name.cpp" -o "$name"
done
"$bin/cover" --baseline >cover.log
```

The original run used the same Rust source built as examples in the
[pinned solver checkout](https://github.com/ArhanChaudhary/omelettehedron/tree/199a29026d4630cc1fa867d7e6246ef08ff68825).
The Cargo project here allows a standalone build. The CPU table is
`phase1.bin`, the GPU input is `cover.bin`. On an RTX 3050 run the following,
adjusting the architecture and host compiler as appropriate.

```sh
nvcc -O3 -std=c++17 -arch=sm_86 "$u/cover.cu" -o cover-gpu
./cover-gpu >run.log
```

With separate machines, only `cover.bin` and the CUDA source are needed on
the GPU machine. Bring `mask0.bin` through `mask3.bin` and `run.log` back.
Then continue from the data directory.

```sh
./analyze >analysis.log
./hitting <histogram.txt >hitting.log
"$bin/joint" . >joint.log
./optimize >optimize.log
./optimize 11 >trade.log
cmp joint-core.txt "$u/results/joint-core.txt"
python3 "$u/clauses.py" joint-core.txt >clauses.lean
"$bin/exceptions" >solutions.tsv
python3 "$u/convert.py" exception-cache representatives.txt
python3 "$u/convert.py" solutions.tsv canonical.txt
python3 "$u/sym.py" representatives.txt canonical.txt
```

The log for `./optimize 11` reports a lower bound from pairs of small masks
and the exact miss count for each printed choice. When those differ, no
claim of optimality is made. The independent closure check should produce
1,658,880 states and 138,240 canonical states. Compare deterministic artifacts
with [SHA256SUMS](results/SHA256SUMS). Output from parallel searches may vary.

## Extended calculation

Generate the 100,540 representatives and their orbit sizes, then provide an
explicit ISO timestamp for the machine's cutoff, including the UTC offset.
The program stops at that wall-clock time or upon completion. Completed
solutions are read back and verified on restart. A partial file alone does
not count as a successful run.

```sh
"$bin/exceptions" . --enumerate >extended.txt
python3 "$u/overnight.py" "$CUTOFF" >run-extended.log 2>&1
```

For a small test or a retry, pass a Unix cutoff and optional zero-based,
half-open range to `"$bin/solve-list" extended.txt "$CUTOFF_UNIX" 0 10`.
The full run requires exactly 100,540 records and a total orbit weight of
4,780,800. The word replay checks the representatives, with the orbit action
used for the rest. The extended calculation does not alter the 12-label
conditional Lean theorem.

## Regenerating the formal inputs

Back at the repository root, compare the native move and symmetry data.

```sh
cd "$root"
c++ -std=c++17 -O2 -Iinclude upper/export_moves.cpp src/move.cpp -o data/upper/export-moves
data/upper/export-moves | diff - lean/Fto/Data.lean
python3 upper/sym.py | diff - lean/Fto/Generators.lean
```

The optional command `python3 upper/batches.py data/upper/representatives.txt`
rewrites the concrete proof inputs. It requires 2,928 distinct starts and
words of length at most 26. Use it on a clean checkout, inspect any changes,
then rebuild Lean. The printed `clauses.lean` fragment is the definition
of `joint` in [Optimal.lean](../lean/Fto/Optimal.lean).

## Other check

[check-symmetric.cjs](check-symmetric.cjs) is an independent Node.js census
of highly symmetric FTO states. It can optionally replay an existing public
solution set. Its header identifies the exact input version. This is a
different subset from the simultaneous depth-11 positions.

## Anchor search

From the repository root build the locked Rust package as above. Run from
`data/upper` with `bin` and `u` set as in the first section.

```sh
"$bin/anchors" 12 >anchors12.log
"$bin/anchors" 13 >anchors13.log
"$bin/anchors" 13 --baseline >anchors13-baseline.log
for a in anchors13 anchors13-baseline; do
    grep -vE '^(anchors by depth|length-13 anchors)' "$a.log" >"$a.summary"
done
cmp anchors13.summary anchors13-baseline.summary
"$bin/anchors" --export
c++ -O3 -std=c++17 "$u/tailcheck.cpp" -o tailcheck
./tailcheck "$root/lean/Fto/Data.lean" >tailcheck.log
```

The CPU census uses one thread. The first invocation preserves the
original depth-12 traversal. The `--export` invocation produces two binary
files for the optional GPU calculation. The `probe` binary is a diagnostic
for the TNoodle comparison. It expects one 72-digit fixed-corner position
in the pinned solver's sticker convention and a populated `local-tables`
directory relative to the working directory.

## GPU anchor and intersection checks

Use `anchors.bin` and, for multi mode, `relative.bin` from the export step.
Use the correct GPU architecture for your device. On the RTX 3050 the
following commands run from the data directory with the variables above.
Run only one multi job at once. A 96-slot job uses about 4.7 GB of GPU
memory. The output counts files and intermediate binaries stay in the data
directory. The optional `-DDEEP` moves the CPU/GPU split from depth 8 to 9.

```sh
nvcc -std=c++17 -O3 -arch=sm_86 "$u/long.cu" -o single
nvcc -std=c++17 -O3 -arch=sm_86 -DDEEP -DMULTI=96 "$u/long.cu" -o multi
for k in 10 12 13 14 15; do ./single "$k" >"single$k.log"; done
for k in 12 13 14 15; do ./multi "$k" >"multi$k.log"; done
python3 "$u/check_census.py" .
python3 "$u/move_symmetry.py"
python3 "$u/normalizer.py" joint.bin
```

The comparison requires the CPU logs from the anchor section. With no
argument, `check_census.py` reads the small logs in `upper/results`. Model
checks, raw layer counts and total comparisons deliberately fail on a
mismatch. Use standard Python with assertions enabled.

## First returns and example replays

```sh
python3 "$u/deepest.py"
"$bin/anchors" 12 --near >near-12.log
"$bin/anchors" 12 --away >away-12.log
```

The optional `"$bin/anchors" --excursions 5` writes the two return lists
to `near5.bin` and `far5.bin` in the current directory. Each 16-byte record
has a start configuration, length, end configuration and zero as four
little-endian u16 fields, then a u64 with the move indices, low nibble
first. The CPU search generates its own lists directly in memory.

Repeat the first-return commands with 13 in place of 12 for both CPU
depth-13 passes. To check a range of cached direct solutions with the
ordinary Lean checker, run from the data directory after building Lean.

```sh
python3 "$u/direct.py" 0 64 >direct-example.lean
(cd "$root/lean" && lake env lean "$root/data/upper/direct-example.lean")
```

The range is half-open. The module proves the solution bound for the
specific starts it lists. Matching those starts to the complete set left
by the selection is a separate obligation.

## Endpoint counts, transfer and orbit closure

Run in the directory containing phase1.bin, mask0.bin through mask3.bin
and joint.bin. For the transfer checks, run the 96-slot multi job at
depths 15 and 16 first.

```sh
c++ -O3 -std=c++17 "$u/multiplicity.cpp" -o multiplicity
./multiplicity joint.bin >multiplicity.log
"$bin/routes" >routes.log
"$bin/exceptions" . --bases >bases.txt
"$bin/exceptions" . --enumerate >extended.txt
"$bin/exceptions" . --thin --bases >thin-bases.txt
"$bin/exceptions" . --thin --enumerate >thin-reps.txt
python3 "$u/extended_check.py"
python3 "$u/extended_check.py" thin
python3 "$u/extended_check.py" combined
for d in 15 16; do
    "$bin/fibres" "counts$d-96.bin"
    "$bin/anchors" --transfer --left "left$d.txt" thin-bases.txt "counts$d-96.bin"
    python3 "$u/rescue.py" "left$d.txt" >"rescue$d.txt"
done
```

The combined check writes combined.txt. With checked words in
exception-cache, the following command generates a standalone Lean
certificate. Pass `--limit 4096` to test the first batch.

```sh
python3 "$u/sliced.py" combined.txt >combined.lean
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake env lean "$root/data/upper/combined.lean")
```

## Recovering physical words from GPU searches

The list of inputs can be any subset of the two representative lists above.
Use the same anchors.bin and relative.bin as the multi run. Queries and
answers stay in the same order. The GPU returns a normalized prefix, or zero
on a miss. The CPU recovers the subgroup suffix and reverses the frame and
checkerboard changes. It replays every complete solution on physical stickers
before publishing a cache entry. The second replay uses native site moves.

```sh
"$bin/anchors" --requests extended.txt thin-reps.txt >queries.log
nvcc -std=c++17 -O3 -arch=sm_86 "$u/witness.cu" -o witness
./witness 12 >witness12.log
"$bin/anchors" --recover --cache >recovery12.log
python3 "$u/convert.py" recovered.tsv recovered-native.txt
```

Repeat with prefix depth 14 or 15 as needed. Preparing queries retains up
to 24 routes per side and skips starters at simultaneous depth eleven.
Repeated recovery never replaces an existing cache entry. Missing words
need a separate search. None of these optimizations affect the Lean replay.

## Verifying or rebuilding the packed certificates

To audit the committed inputs directly, run `python3 upper/check_words.py`
from the repository root. This replays each lane in the native model and
counts disjoint orbits. Optionally pass `data/upper` to compare the starts
and individual orbit sizes with extended.txt and remaining.txt generated
by the combined closure check.

To regenerate the split modules, use the data directory. First complete the
extended search and any GPU recovery above. Give the solver a Unix cutoff
for the remaining representatives. Run the generation commands from a
separate checkout when comparing against the original solution choices.

```sh
"$bin/solve-list" remaining.txt "$CUTOFF_UNIX" 0 56714 --rescue 56714 2695680 >remaining.tsv
cd "$root/lean"
python3 "$u/sliced.py" ../data/upper/extended.txt --namespace Extended --split Fto/Words >Fto/Extended.lean
python3 "$u/sliced.py" ../data/upper/remaining.txt --namespace Remaining --split Fto/Words >Fto/Remaining.lean
LEAN_NUM_THREADS=2 lake build
python3 "$u/check_words.py" ../data/upper
```

## Full corner fibres

Run from the repository root. These generators use the committed solution
modules. The converted solution words are padded to length 32 using
inverse pairs and, for odd lengths, replacing one turn by two inverse
turns. Each move occupies four bits. The checker replays the padded words.

```sh
python3 upper/corner_rows.py >lean/Fto/CornerRows.lean
python3 upper/corner_network.py
python3 upper/fibre_words.py
(cd lean && LEAN_NUM_THREADS=2 lake build Fto.BaseCover)
python3 upper/check_bases.py data/upper
```

Omit the last argument to check_bases.py for a standalone orbit census.
To test the four reported hard positions, from the repository root run
`cut -d' ' -f1 upper/results/known-labels.log | upper/target/release/probe --labels`.
The program also accepts one physical scramble per line without rotations.

## First returns on CUDA

Use the two excursion files from the CPU export, anchors.bin and
relative.bin. Run in the data directory. The excursion kernels expect a
depth-eight split, so omit `-DDEEP`.

```sh
for mode in 1 2; do
    nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=$mode "$u/long.cu" -o "jump$mode"
    for d in 12 13 14 15; do
        "./jump$mode" "$d" >"ret-$mode-$d.log"
    done
done
python3 "$u/check_census.py" .
```

## Optimizing after the direct comparisons

From the data directory, after generating combined-bases.txt, rebuild
the joint and optimize executables and run the following commands.

```sh
"$bin/joint" --removed >removed.txt
./optimize --removed >remaining-opt.log
cmp removed.txt "$u/results/removed.txt"
cmp remaining-core.txt "$u/results/remaining-core.txt"
python3 "$u/residual.py" >residual.lean
cmp residual.lean "$root/lean/Fto/Residual.lean"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Residual)
```

Each subproof checks at most a small subtree. The branch theorem combines
them without asking the kernel to expand the whole search at once.

## Checking the joint exception filter

Use the data directory containing the masks. The generator writes the
finite inputs and split proofs in lean/Fto. Each check enumerates all 81
edge lifts of one representative.

```sh
"$bin/exceptions" . --ae >single-ae.txt
python3 "$u/join_data.py"
python3 "$u/check_join.py"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Joined)
```

The audit checks the external single-side lists against the Lean inputs.
The kernel establishes the implication for any physical state meeting
the two single-side predicates.

## Native finish templates

Run from the repository root. The two --lean options regenerate
the tracked symmetry and ring tables. Compare them before building.

```sh
cargo build --release --locked --manifest-path upper/Cargo.toml --bin destinations
upper/target/release/destinations | sed 's/ *$//' | diff - upper/results/destinations.log
python3 upper/destinations.py | diff - lean/Fto/Destinations.lean
python3 upper/stabilize.py --lean | diff - upper/results/stabilize.log
python3 upper/ring_targets.py --lean | diff - upper/results/ring_targets.log
git diff --exit-code -- lean/Fto/Stabilizers.lean lean/Fto/RingTargets.lean
(cd lean && LEAN_NUM_THREADS=1 lake build)
```

## Longer excursion run and the 33-signature cutoff

Run in the data directory. Use jump2 and the 96-slot counts16 file from
the earlier steps. Run check_census.py in a directory containing the
earlier logs as well.

```sh
./jump2 16 >ret-2-16.log
"$bin/fibres" away-counts16-96.bin >away-fibres16.log
"$bin/anchors" --transfer --left away-left16.txt thin-bases.txt counts16-96.bin away-counts16-96.bin >away-transfer16.log
RAYON_NUM_THREADS=4 "$bin/routes" --deep >routes32.log
for n in 12 27 32; do
    "$bin/exceptions" . --through "$n" --bases >"deep$n-bases.txt"
done
cmp deep12-bases.txt thin-bases.txt
for n in 27 32; do
    "$bin/anchors" --transfer --left "deep$n-left.txt" "deep$n-bases.txt" counts16-96.bin away-counts16-96.bin >"deep$n-transfer.log"
done
python3 "$u/rescue.py" deep32-left.txt >deep32-reps.txt
"$bin/solve-list" deep32-reps.txt "$CUTOFF_UNIX" 0 353 --rescue 353 13410
python3 "$u/sliced.py" deep32-reps.txt --namespace Survivors --split "$root/lean/Fto/Words" >"$root/lean/Fto/Survivors.lean"
python3 "$u/check_deep.py" .
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build)
```

For a standalone audit run `python3 upper/check_deep.py` from the repository
root. No local solver cache is needed. To recreate certificates with a
different cache the words may vary. The physical input positions and the
orbit sizes should agree.

## Additional direct words and optimization

In the data directory with the mask files and routes32.log, run

```sh
"$bin/exceptions" . --through 20 --new --bases >new20-bases.txt
"$bin/exceptions" . --through 20 --new --enumerate >new20.txt
"$bin/exceptions" . --through 20 --new --compact --enumerate >compact20.txt
cmp new20.txt compact20.txt
"$bin/anchors" --requests new20.txt
./witness 14
"$bin/anchors" --recover --cache
"$bin/solve-list" new20.txt "$CUTOFF_UNIX" 0 49428 --rescue 49428 2350080
python3 "$u/new_twenty.py" new20.txt
python3 "$u/check_bases.py" --wide .
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Twenty)
```

Rebuild joint and optimize first. The count passed to each executable is
the number of distinct noncorner bases in that input. These comparisons
assume the older combined-bases.txt and the new deep32-bases.txt.

```sh
for d in 20 32; do
    mkdir -p "opt$d"
    if [ "$d" = 20 ]; then base=new20-bases.txt; else base=deep32-bases.txt; fi
    LC_ALL=C sort -u combined-bases.txt "$base" >"opt$d/combined-bases.txt"
    (cd "opt$d"
     ln -sf ../phase1.bin ../joint.bin .
     n=$(awk 'END{print NR}' combined-bases.txt)
     "$bin/joint" --removed "$n" >removed.txt
     ../optimize --removed "$n" >optimization.log
     for f in optimization.log removed.txt remaining-core.txt; do
         cmp "$f" "$u/results/opt$d-$f"
     done)
done
python3 "$u/residual.py" --deep | diff - "$root/lean/Fto/DeepOptimal.lean"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.DeepOptimal)
```

## Repeated first returns

Start with the inputs to the first returns on CUDA above. The CPU walk
includes both radius-one and longer-range excursions through length five.

```sh
"$bin/anchors" 13 --repeat >repeat-cpu-13.log
nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT "$u/long.cu" -o repeat2
for d in 12 13 14 15; do ./repeat2 "$d" >"repeat-$d.log"; done
python3 "$u/check_census.py" .
```

## Disjoint families

Run in the data directory after the through-20 comparison. The two
16-turn counts files are from the ordinary and one-excursion GPU runs.
The external base files are needed only for the comparison option.

```sh
c++ -O3 -std=c++17 "$u/focus.cpp" -o focus
./focus opt20/removed.txt
python3 "$u/families.py" counts16-96.bin away-counts16-96.bin
for tag in 11 15; do
    if [ "$tag" = 11 ]; then mask=526334; count=28800000
    else mask=133691392; count=391680; fi
    ./optimize --restrict "$mask"
    "$bin/exceptions" . --mask "$mask" "$count" --bases >"ring$tag-bases.txt"
    "$bin/exceptions" . --mask "$mask" "$count" --ae >"ae$tag.txt"
    "$bin/exceptions" . --mask "$mask" "$count" --exclude opt20/combined-bases.txt \
        --enumerate --compact >"only$tag.txt"
done
python3 "$u/check_families.py" .
python3 "$u/family_join.py"
(cd "$root/lean" && LEAN_NUM_THREADS=2 lake build)
```

The Lean tables are self-contained. To regenerate their words, use a
remote GPU directory with witness, relative.bin and anchors.bin. Set
HOST to the SSH host, REMOTE to the absolute directory and CUTOFF_UNIX
to the stopping time. Use separate batch folders for different inputs.
The CPU solver may return different valid words on another run.

```sh
python3 "$u/gather.py" "$HOST" "$REMOTE" split12 12 "$CUTOFF_UNIX" only11.txt only15.txt
python3 "$u/gather.py" "$HOST" "$REMOTE" split14 14 "$CUTOFF_UNIX" split12/left.txt
python3 "$u/family_words.py" || {
    test -s family-missing.txt
    n=$(wc -l <family-missing.txt | tr -d ' ')
    w=$(awk '{a+=$2}END{print a}' family-missing.txt)
    "$bin/solve-list" family-missing.txt "$CUTOFF_UNIX" 0 "$n" --rescue "$n" "$w"
    python3 "$u/family_words.py"
}
python3 "$u/check_families.py" .
python3 "$u/family_join.py"
```

For depth 16 run the following after both 16-turn counts files are
available. Use a fresh output directory for the 299 representatives
so this check leaves the earlier rescue words intact.

```sh
./repeat2 16 >repeat-16.log
python3 "$u/check_census.py" .
python3 "$u/families.py" counts16-96.bin away-counts16-96.bin repeat-away-counts16-96.bin
"$bin/anchors" --transfer --left repeat-left.txt deep32-bases.txt \
    away-counts16-96.bin repeat-away-counts16-96.bin >repeat-transfer16.log
python3 "$u/rescue.py" repeat-left.txt >repeat-rescue.txt
python3 -c "from pathlib import Path as P; a,b=[set(P(f).read_text().splitlines()) for f in ('deep32-left.txt','repeat-left.txt')]; assert len(a)==13410 and len(b)==11070 and b<=a"
"$bin/anchors" --long-jumps >long-jumps.log
```

The last command produces long-jumps.bin, checked on all edge lifts.
It is an input for the longer-branch experiments and was not used in
the repeated depth-16 record above.

## Native short keys

The inputs for this step already live in the repository. Run from the
data directory defined above. C++ and Python read the same native moves,
but independently compute the displacements and replay the words. Use
`--lean` to regenerate the source pages, or omit it for the numerical
audit. Use the same binary records for both passes.

```sh
python3 "$u/key_inputs.py"
c++ -O3 -std=c++17 "$u/key_search.cpp" -o key_search
./key_search 11 >key11.log
./key_search 12 >key12.log
python3 "$u/key_pages.py" --lean >native-keys.log
python3 "$u/key_pages.py" --top 12 --lean >native-keys12.log
for n in 12 13 14; do
    ./key_search "$n" 1 11 --tails >"tails$n.log"
    python3 "$u/audit_tails.py" "$n" >"audit$n.log"
done
(cd "$root/lean" && LEAN_NUM_THREADS=2 lake build Fto.SparseFinishes)
```

Each key file contains little-endian records `<12sQQB` holding the twelve
colours, the A word, the solution word, and the frame. A leading 1 nibble
delimits a word, with its first move next to the delimiter. Each tail
record `<B12sQQBI` adds a leading ring ID and trailing residual mask. The
bits in that mask are ordered as in `Shell.tails`.

Regenerate the flip-partner indices and the partial sums for the
relative thirteen-turn test from the committed shell rows.

```sh
python3 "$u/relative_map.py"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.FastCount)
```


Recreate the alternate 12-turn pages from the depth-12 tail file. The
original sparse pages determine the key order. Each alternate page imports
its matching primary page and shares its ring and colours.

```sh
python3 "$u/paired_keys.py" >paired.log
(cd "$root/lean" && LEAN_NUM_THREADS=2 lake build Fto.TwinFinishes Fto.MarkedCount)
```

Generate the relative symmetry table and check the 13-turn alternatives.
The 58 U pages inherit their original keys and first two words via the T
pages. The generated flags include all passing T lanes.

```sh
python3 "$u/orbit13.py"
python3 "$u/triple_keys.py" >triples.log
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.TripleFinishes)
```

### Bounded breadth experiment

Use the same data as for repeated excursions, including long-jumps.bin.
The CUDA stage uses about 7.3 GB of free device memory. Run it separately
from other GPU jobs.

```sh
nvcc -std=c++17 -arch=sm_86 -O3 -DFRONT=40 -DPRIME=14 -DEXTRA=7 "$u/beam.cu" -o beam147
./beam147 16 >beam147-16.log
mv beam40-p14-j7-repeat-away-counts16-96.bin beam147-counts16-96.bin
python3 "$u/families.py" beam147-counts16-96.bin >beam147-families.log
"$bin/anchors" --transfer --left merged-left.txt deep32-bases.txt \
    away-counts16-96.bin repeat-away-counts16-96.bin beam147-counts16-96.bin >merged-transfer.log
python3 "$u/rescue.py" merged-left.txt >merged-rescue.txt
python3 -c "from pathlib import Path as P; a,b=[set(P(f).read_text().splitlines()) for f in ('repeat-left.txt','merged-left.txt')]; assert len(a)==11070 and len(b)==10998 and b<a"
python3 "$u/check_census.py"
```

### Direct tail words

After generating and auditing the native depth-14 tail file, the CPU-only
replay needs no GPU, pruning tables, or dependency on the search solver.

```sh
python3 "$u/final_words.py"
```

To repeat the discovery searches, start in the data directory with the
same five GPU input tables as the breadth experiment. Run the following
in Bash. If using a separate GPU host, leave the large shared tables there
and copy queries.bin there and answers.bin back at each step. Paths in
this recipe assume the two stages share the working directory.

```bash
python3 "$u/tail_requests.py"
run_tail_search() {
    local input=$1 output=$2 depth=$3
    shift 3
    nvcc -std=c++17 -arch=sm_86 -O3 "$@" "$u/witness.cu" -o witness
    (
        cd "$input" || exit 1
        ln -sf ../{anchors,relative,near5,far5,long-jumps}.bin .
        "$bin/anchors" --finish-requests targets.txt &&
        ../witness "$depth" &&
        "$bin/anchors" --recover
    ) && python3 "$u/tail_requests.py" "$input" "$output"
}
run_tail_search tail14 tail15 15
run_tail_search tail15 tailEarly 15 -DRETURNS=2
run_tail_search tailEarly tailNext 15 -DRETURNS=2 -DEARLY
run_tail_search tailNext tailFar 15 -DRETURNS=2 -DLONG_RETURN
run_tail_search tailFar tailMiddle 15 -DRETURNS=2 -DLONG_RETURN -DEARLY
run_tail_search tailMiddle tailFinal 15 -DRETURNS=2 -DLONG_RETURN -DMIDDLE_RETURN
run_tail_search tailFinal tailAfter16 16 -DRETURNS=2 -DEARLY
run_tail_search tailAfter16 tailCPU 16 -DRETURNS=2 -DLONG_RETURN -DEARLY
cp "$u/results/tail-cpu.tsv" tailCPU/recovered.tsv
python3 "$u/final_words.py" --collect
```

For these final three cases the committed file avoids timing-dependent
retries. To search afresh, extract the first field of targets.txt and
append a space and weight 1 to each line. Use solve-list with its absolute
Unix cutoff, range 0 to 3, and `--finish 3 3` from a directory with
local-tables and an independent exception-cache. The optional final
`--pairs` starts with two-turn prefixes. A timeout leaves a case open.

The GPU answer format reserves zero for missing words. Ordinary prefixes
of at most 15 turns use low-nibble-first encoding terminated by 1.
A set bit 63 instead marks exactly 16 moves. The low four bits give the
first move and fifteen base-15 digits encode the rest in execution order,
skipping the previous move in each alphabet. Recovered answers must
still solve their original input.

### Thirteen-turn primary solutions

The new-key search consumes the native key inputs and the eleven
key*-12.bin files. Its records use the same layout as the tail search,
except that the final 32 bits store the remaining count after the
solution instead of a bit mask.

```sh
python3 "$u/thin9.py"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Thin9)
c++ -O3 -std=c++17 "$u/key_search.cpp" -o key_search
./key_search 13 1 11 --new13 >new13.log
python3 "$u/audit_new13.py" >audit-new13.log
python3 "$u/pair13.py" >pair13.log
```

### Full two-list kernel replay

To check the committed proof inputs, run the last command alone.
To regenerate them, work in data/upper with the earlier key*-12.bin,
U flags and tails-14-1-11.bin. The word archive replaces the entire
individual GPU and CPU recovery stage.

```sh
python3 "$u/tail_pages.py" >compact.log
python3 "$u/tail_pages.py" archive >final-groups.log
python3 "$u/merge_keys.py" >merge-inputs.log
(cd "$root/lean" && LEAN_NUM_THREADS=2 lake build Fto.CompletedKeys)
```

Expect 66,385 unmarked keys, 2,124,320 lanes with zero missing words,
and 1,183,784 merged keys. The top-level lake build also prints the
axiom dependencies of `Union.census` and `Union.reduce32`.

### First returns in the native search

Use the original data/upper directory with native-key.bin, key*-12.bin
and new13-1-11.bin. The new search writes distinct filenames and puts
the additional keys in a subdirectory.

```sh
c++ -O3 -std=c++17 "$u/test_returns.cpp" -o test_returns
./test_returns 7 >native-returns.log
c++ -O3 -std=c++17 "$u/key_search.cpp" -o key_search
./key_search 11 1 11 --returns 7 >newret711.log
./key_search 12 1 11 --returns 7 >newret712.log
python3 "$u/return_keys.py" >return-keys.log
python3 "$u/return_pages.py" 11
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.ReturnShort Fto.PairNine)
(
    cd returns7
    ../key_search 12 1 11 --tails 7 >tails12.log
    python3 "$u/audit_tails.py" --expected 453289 12 >audit12.log
)
```

The optional limit in the tails command includes both ordinary paths
and paths with first returns. The primary --returns mode emits only
paths containing a return.

For the four-way merge and alternate witnesses, continue in data/upper.

```sh
python3 "$u/return_pages.py" 12
python3 "$u/return_merge.py" >return-merge.log
(cd "$root/lean" && LEAN_NUM_THREADS=2 lake build Fto.ReturnBase)
(
    cd returns7
    ../key_search 13 1 11 --tails 7 >tails13.log
    python3 "$u/audit_tails.py" --expected 453289 13 >audit13.log
)
```

### Repeated short and long returns

Run on the GPU host with anchors.bin, relative.bin, near5.bin,
far5.bin and long-jumps.bin. Return the logs and counts to data/upper
for the family and native checks.

```sh
nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT -DSEVEN "$u/long.cu" -o seven-gpu
for d in 12 13 14 15 16; do
    ./seven-gpu "$d" >"seven-$d.log"
    python3 "$u/families.py" "seven-repeat-away-counts$d-96.bin" >"seven-$d-families.log"
done
python3 "$u/check_seven.py" >seven-compare.log
python3 "$u/check_census.py" .
python3 "$u/projection_test.py" repeat-away-counts16-96.bin >projection-test.log
```

The cross-check also writes the shortest observed 12-or-less solution
for each of the 1,716,798 reached native keys to the seven subdirectory.

### Checked return pairs

Use the 12- and 13-turn alternate witnesses in data/upper/returns7.
Run from data/upper.

```sh
python3 "$u/return_pairs.py" >return-pairs.log
(cd "$root/lean" && LEAN_NUM_THREADS=2 lake build Fto.ReturnCensus)
```

Expect 46 alternate pages covering 376,974 of the 453,289 entries and
2,442,080 remaining shifts for this list.

### Alternative recovery of the original 40,479 tails

From data/upper, after both native 13-turn runs on the original and
return lists and the original 14-turn tails run, use the original
tail14/targets.txt. The optional extra files are in traversal order.
Keep their order fixed to reproduce the word checksums.

```sh
c++ -O3 -std=c++17 "$u/reverse.cpp" -o reverse
reverse_run() {
    d="$1"; jump="$2"; targets="$3"; base="$4"
    ./reverse "$d" "$jump" "$targets" "$base.tsv" new13-1-11.bin \
        tails-14-1-11.bin returns7/tails-13-1-11.bin >"$base.log"
    python3 "$u/reverse_check.py" "$targets" "$base.tsv" "$base-left.txt" >>"$base.log"
}
reverse_run 5 5 tail14/targets.txt reverse5
reverse_run 8 7 reverse5-left.txt reverse8
test ! -s reverse8-left.txt
cmp reverse5.log "$u/results/reverse5.log"
cmp reverse8.log "$u/results/reverse8.log"
```

### Corner transport versus direct evaluation

Use the earlier deep32, repeat and merged residual lists and the
single GPU counts file. Rebuild the anchors binary with Cargo.

```sh
for mode in transport transfer; do
    "$bin/anchors" "--$mode" --left "seven15-$mode-left.txt" deep32-bases.txt \
        seven-repeat-away-counts15-96.bin >"seven15-$mode.log"
done
python3 "$u/check_transport.py" seven15 >seven15-check.log
cmp seven15-check.log "$u/results/seven15-check.log"
```

### Native and GPU comparisons at depth thirteen

After check_seven.py has written the union through twelve, run from
data/upper. Native witnesses are retained without a 96-slot cap.

```sh
c++ -O3 -std=c++17 "$u/key_search.cpp" -o key_search
(
    cd seven
    ../key_search 13 1 11 --new13 7 >new13.log
    python3 "$u/audit_new13.py" --prior 1716798 >audit-new13.log
)
python3 "$u/small_nine.py" --audit >small-nine.log
python3 "$u/key_translate.py" >key_translate_checked.log
cmp small-nine.log "$u/results/small-nine.log"
cmp key_translate_checked.log "$u/results/key_translate_checked.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.SmallNine Fto.ThirteenBase)
```

For the optional alternate jump test, use the same data as the GPU
seven-turn experiment. Copy the counts file back before comparing.

```sh
nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT -DSEVEN -DOPEN_JUMP "$u/long.cu" -o seven-open
./seven-open 13 >open-13.log
python3 "$u/key_translate.py" --compare open-seven-repeat-away-counts13-96.bin >seven-open-translate.log
cmp seven-open-translate.log "$u/results/seven-open-translate.log"
```

### Nine-turn index and symmetry generators

Run from the repository root. The generators consume the existing Lean
subgroup data. No native or GPU binary output is used by these checks.

```sh
python3 upper/nine_index.py
python3 upper/nine_motion.py
(cd lean && LEAN_NUM_THREADS=1 lake build Fto.NineTest Fto.NineGenerators)
```

### Eight-turn returns

From data/upper with the seven/ primary records and new13 file present,
rebuild the Rust anchors binary, then run the two independent enumerations.

```sh
"$bin/anchors" --eight-jumps >eight-jumps.log
shasum -a 256 -c "$u/results/eight-jumps.sha256"
c++ -O3 -std=c++17 "$u/test_returns.cpp" -o test_returns
./test_returns 8 >native-eight.log
c++ -O3 -std=c++17 "$u/key_search.cpp" -o key_search
./key_search 12 1 11 --returns 8 >newret812.log
python3 "$u/eight_keys.py" >eight-keys.log
python3 "$u/check_seven.py" --limit 8 --prepare >eight-prepare.log
cmp eight-keys.log "$u/results/eight-keys.log"
```

The GPU needs eight-jumps.bin in place of long-jumps.bin and the same
other inputs used for seven-move jumps.

```sh
nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT -DEIGHT -DOPEN_JUMP "$u/long.cu" -o eight-open
```

Run the GPU on the same machine as the jump tables, then put the counts
in data/upper for the native comparisons. Use the native binary built above.

```sh
for d in 12 13 14 15; do
    ./eight-open "$d" >"eight-$d.log"
    python3 "$u/families.py" "open-eight-repeat-away-counts$d-96.bin" >"eight-$d-families.log"
done
python3 "$u/check_seven.py" --limit 8 >eight-compare.log
(
    cd eight
    ../key_search 13 1 11 --new13 8 >new13.log
    python3 "$u/audit_new13.py" --prior 1829963 >audit-new13.log
)
python3 "$u/key_translate.py" --folder eight --compare open-eight-repeat-away-counts13-96.bin >eight-open-translate.log
cmp eight-open-translate.log "$u/results/eight-open-translate.log"
cmp eight/audit-new13.log "$u/results/eight-audit-new13.log"
(
    cd returns7
    ../key_search 14 1 11 --tails 7 >tails14.log
    python3 "$u/audit_tails.py" --expected 453289 14 >audit14.log
)
python3 "$u/check_census.py"
```

### Nine-turn pair table

Run from the repository root after generating the index and motions.

```sh
python3 upper/nine_buckets.py
python3 upper/nine_routes.py
(cd lean && LEAN_NUM_THREADS=1 lake build Fto.NineComplete Fto)
```

The representative rows are sorted by the two twelve-bit tail indices.
The kernel checks their membership, ordering, multiplicities and all
corner transports. The root module prints the axioms of NineRoutes.checked.


### Compressed returns through nine turns

Rebuild the Rust anchors binary. Run from data/upper using the same
files as the eight-turn experiment. Include long-jumps.bin and eight-jumps.bin for
the host-side comparison. On the GPU host use the two new jump tables
alongside the short jump and anchor data.

```sh
for n in 7 9; do
    "$bin/anchors" --orbit-jumps "$n" >"orbit-jumps$n.log"
    c++ -std=c++17 -O3 -DORBIT_LEN="$n" "$u/orbit_compare.cpp" -o "orbit_compare$n"
    "./orbit_compare$n"
done
shasum -a 256 -c "$u/results/orbit-jumps.sha256"
for n in 7 9; do
    nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT -DORBIT_LEN="$n" -DOPEN_JUMP -DKEEP_PARTIAL "$u/long.cu" -o "orbit$n"
done
./orbit7 13 >orbit7-13.log
cmp open-13.log orbit7-13.log
cmp open-seven-repeat-away-counts13-96.bin open-orbit7-repeat-away-counts13-96.bin
for d in 12 13 14; do
    ./orbit9 "$d" >"orbit9-$d.log"
    python3 "$u/families.py" "open-orbit9-repeat-away-counts$d-96.bin" >"orbit9-$d-families.log"
done
python3 "$u/check_census.py"
```

The optional KEEP_PARTIAL flag writes a second file ending in .partial,
containing sorted subgroup indices and solution lengths for incomplete
keys with at least one witness. It has no effect on the coverage counts.

### Shared finish experiment

From data/upper, build anchors with the physical route exporter. Repeat
the two transfer methods with the depth-sixteen counts and the previous
deep32 input files. Use the native search files from both seven/ and eight/.

```sh
for mode in transfer transport; do
    "$bin/anchors" "--$mode" --left "seven16-$mode-left.txt" deep32-bases.txt \
        seven-repeat-away-counts16-96.bin >"seven16-$mode.log"
done
python3 "$u/check_transport.py" seven16 >seven16-check.log
cmp seven16-check.log "$u/results/seven16-check.log"
mkdir -p point16
(
    cd point16
    test -e phase1.bin || ln -s ../phase1.bin phase1.bin
    "$bin/anchors" --requests ../seven16-transport-left.txt >requests.log
    "$bin/anchors" --physical-routes
)
python3 "$u/route_cover.py" point16 >point16/targets.log
c++ -O3 -std=c++17 "$u/reverse.cpp" -o reverse
endpoints_run() {
    d="$1"; jump="$2"; targets="$3"; base="point16/rev$d"
    ./reverse "$d" "$jump" "$targets" "$base.tsv" new13-1-11.bin \
        tails-14-1-11.bin returns7/tails-13-1-11.bin seven/new13-1-11.bin \
        eight/new13-1-11.bin >"$base.log"
    python3 "$u/reverse_check.py" "$targets" "$base.tsv" "$base-left.txt" >>"$base.log"
}
endpoints_run 6 5 point16/targets.txt
python3 "$u/route_cover.py" point16 point16/rev6.tsv >point16/check6.log
endpoints_run 9 7 point16/rev6-left.txt
python3 "$u/route_cover.py" point16 point16/rev6.tsv point16/rev9.tsv >point16/check9.log
cmp point16/check9.log "$u/results/point16-check9.log"
test ! -s point16/left.txt
endpoints_run 11 8 point16/rev9-left.txt
test ! -s point16/rev11-left.txt
python3 "$u/route_certificate.py" point16 point16/rev6.tsv point16/rev9.tsv point16/rev11.tsv
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.SharedRoutes Fto)
python3 "$u/partial_check.py" point16 open-orbit9-repeat-away-counts14-96.bin >point16/partial14.log
cmp point16/partial14.log "$u/results/point16-partial14.log"
```

The last two commands need the optional .partial file from the GPU.
The native replay and the Lean certificates have no such dependency.

### Single-checkerboard entrance theorem

From the repository root, regenerate the finite B-index comparisons and
build the reduction. The proofs refer directly to the 50 rows in JoinData11.

```sh
python3 upper/entrance_checks.py
(cd lean && LEAN_NUM_THREADS=1 lake build Fto.EntranceStep Fto)
```

### Extended signatures and the noncorner symmetry reduction

Rebuild the Rust binaries including fold. Run from data/upper after the
32-signature and seven16 runs. Keep thin32.txt and routes32.log in place.

```sh
RAYON_NUM_THREADS=2 "$bin/routes" --extended 40 >routes40.log
awk '$2<=32' thin40.txt | cmp - thin32.txt
for n in 0 40; do
    "$bin/exceptions" --extended 40 --through "$n" --bases >"deep$n-bases.txt"
done
shasum -a 256 -c "$u/results/routes40.sha256"
for n in 32 40; do
    "$bin/fold" bases "deep$n-bases.txt" deep0-bases.txt >"fold$n.txt" 2>"fold$n.log"
    "$bin/fold" join "$n" deep0-bases.txt >"joined$n.txt"
    cmp "joined$n.txt" "fold$n.txt"
    "$bin/anchors" --transport --left "fold$n-left.txt" "fold$n.txt" seven-repeat-away-counts16-96.bin >"fold$n-transport.log"
    "$bin/fold" expand "fold$n-left.txt" >"fold$n-expanded.txt" 2>"fold$n-expand.log"
    python3 "$u/check_fold.py" "$n" >"fold$n-check.log"
    cmp "fold$n-check.log" "$u/results/fold$n-check.log"
done
"$bin/anchors" --transfer --left fold40-direct-left.txt fold40.txt seven-repeat-away-counts16-96.bin >fold40-direct.log
cmp fold40-direct.log fold40-transport.log
cmp fold40-direct-left.txt fold40-left.txt
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.ExtendedRoutes Fto.LongFamily Fto)
```

### Remaining shifts on the seven-turn return list

Run from data/upper using the earlier reverse_run function with its
original three input files. Keep the order of those files. The committed
Lean pages can be verified separately without these search inputs.

```sh
(cd returns7 && python3 "$u/tail_requests.py" --depth 13 --native-only --expected 928292 >targets13.log)
reverse_run 4 4 returns7/native13/targets.txt returns7/rev4
reverse_run 6 5 returns7/rev4-left.txt returns7/rev6
reverse_run 8 7 returns7/rev6-left.txt returns7/rev8
reverse_run 10 7 returns7/rev8-left.txt returns7/rev10
test ! -s returns7/rev10-left.txt
for n in 4 6 8 10; do
    cmp "returns7/rev$n.log" "$u/results/ret7-reverse$n.log"
done
(
    cd returns7 || exit 1
    python3 "$u/tail_pages.py" --returns >compact.log
    python3 "$u/tail_pages.py" --returns rev4.tsv rev6.tsv rev8.tsv rev10.tsv >return-groups.log
    cmp return-groups.log "$u/results/ret7-groups.log"
)
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.ReturnComplete Fto)
```

### Ten-turn returns and the depth-fifteen comparison

Run from data/upper after building the Rust binaries and producing the
previous jump tables. The host comparison needs eight-jumps.bin from the
eight-turn run. Use the same GPU inputs and compilation options as for
orbit9, including KEEP_PARTIAL to reproduce the shift test.

```sh
"$bin/anchors" --orbit-jumps 10 >orbit-jumps10.log
shasum -a 256 -c "$u/results/orbit-jumps10.sha256"
python3 "$u/check_orbit_prefix.py" | diff - "$u/results/orbit10-prefix.log"
for n in 9 10; do
    c++ -std=c++17 -O3 -DORBIT_LEN="$n" "$u/orbit_compare.cpp" -o "orbit_compare$n"
    "./orbit_compare$n"
done >orbit10-compare.log
cmp orbit10-compare.log "$u/results/orbit10-compare.log"
nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT -DORBIT_LEN=10 -DOPEN_JUMP -DKEEP_PARTIAL "$u/long.cu" -o orbit10
./orbit9 15 >orbit9-15.log
python3 "$u/families.py" open-orbit9-repeat-away-counts15-96.bin >orbit9-15-families.log
python3 "$u/partial_check.py" point16 open-orbit9-repeat-away-counts15-96.bin | diff - "$u/results/point16-partial15.log"
python3 "$u/check_census.py"
```

### All mixed depths and partial-key transport

From data/upper, rebuild fold and anchors. Keep mask0.bin, phase1.bin,
the depth-fifteen orbit9 files including .partial, and the earlier
deep0-bases.txt and fold32.txt files in place. The lazy mode stops taking
new words after every corner has a complete-key hit. Both modes then
test the exact shifts on the remaining corners.

```sh
db=open-orbit9-repeat-away-counts15-96.bin
for mode in partial lazy; do
    "$bin/anchors" "--$mode" --left "fold32-$mode-left.txt" fold32.txt "$db" >"fold32-$mode.log"
    cmp "fold32-$mode.log" "$u/results/fold32-$mode.log"
done
cmp fold32-partial-left.txt fold32-lazy-left.txt
"$bin/fold" expand fold32-lazy-left.txt >fold32-lazy-expanded.txt
"$bin/fold" join eleven deep0-bases.txt >mixed.txt 2>mixed.log
shasum -a 256 -c "$u/results/mixed.sha256"
"$bin/anchors" --lazy --left mixed-left.txt mixed.txt "$db" >mixed-transfer.log
"$bin/fold" expand mixed-left.txt >mixed-expanded.txt 2>mixed-expand.log
cmp mixed-transfer.log "$u/results/mixed-transfer.log"
cmp mixed-expanded.txt fold32-lazy-expanded.txt
python3 "$u/check_mixed.py" | diff - "$u/results/mixed-check.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Mixed Fto)
```

### Minimum layers through eleven and combined cutoff 48

Use the mixed setup above, plus joint.bin and the depth-32 thin list.
Rebuild routes, fold and anchors. Run from data/upper.

```sh
"$bin/routes" --minimum >minimum.log
cmp minimum.log "$u/results/minimum.log"
RAYON_NUM_THREADS=2 "$bin/routes" --extended 48 >routes48.log
awk '$2<=32' thin48.txt | cmp - thin32.txt
"$bin/fold" join 48 deep0-bases.txt >fold48.txt 2>fold48.log
shasum -a 256 -c "$u/results/routes48.sha256"
for n in 4 6 8 9 11; do
    "$bin/fold" join "min$n" deep0-bases.txt >"min$n.txt" 2>"min$n.log"
    shasum -a 256 -c "$u/results/min$n.sha256"
done
for name in fold48 min4 min6 min8 min9 min11; do
    "$bin/anchors" --lazy --left "$name-left.txt" "$name.txt" "$db" >"$name-transfer.log"
    "$bin/fold" expand "$name-left.txt" >"$name-expanded.txt" 2>"$name-expand.log"
    cmp "$name-transfer.log" "$u/results/$name-transfer.log"
done
python3 -B "$u/check_layers.py" | diff - "$u/results/layers.log"
```

### Primary witnesses through thirteen

From data/upper with the earlier key files, returns7 and
seven/new13-1-11.bin in place, run

```sh
python3 "$u/thirteen_pages.py" | diff - "$u/results/thirteen-pages.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.ThirteenClosure Fto)
```

This regenerates the H pages and the T merge pages. The Lean proofs can
also be checked from the committed certificates without regenerating them.

### Spatial traversal

Use the same directory and database as the minimum-layer audit.
The compact join omits the 144 direct controls. Check the folded controls
and the two previous transfers first.

```sh
for n in 32 eleven 48 min12 min13; do
    name="rep$n"
    "$bin/fold" reps "$n" deep0-bases.txt >"$name.txt" 2>"$name.log"
    shasum -a 256 -c "$u/results/$name.sha256"
    if [ "$n" = 48 ]; then continue; fi
    "$bin/anchors" --spatial --left "$name-left.txt" "$name.txt" "$db" >"$name-transfer.log"
    cmp "$name-transfer.log" "$u/results/$name-transfer.log"
    "$bin/fold" expand "$name-left.txt" >"$name-expanded.txt" 2>"$name-expand.log"
done
python3 -B "$u/check_spatial.py" 13 | diff - "$u/results/spatial13.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Spatial Fto)
```

### Full-projection test

Rebuild uniform and use phase1.bin, mask0.bin, anchors.bin and the
nine-turn prefix-fifteen counts in data/upper.

```sh
RAYON_NUM_THREADS=1 python3 -B "$u/uniform_sample.py" "$bin/uniform" >uniform15.log
cmp uniform15.log "$u/results/uniform15.log"
RAYON_NUM_THREADS=1 "$bin/uniform" --refine 3441771689 2735755139 1026107997 88630 >uniform-refine.log
cmp uniform-refine.log "$u/results/uniform-refine.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Uniform Fto)
```

### Long-family witnesses

Use the existing native key and anchor tables, the earlier plain and
ret8 keys and the open-eight prefix-twelve counts. From data/upper run

```sh
c++ -std=c++17 -O3 "$u/key_search.cpp" -o native8
mkdir -p long23
(
    cd long23
    ln -sf ../anchors.bin anchors.bin
    ln -sf ../native-key.bin native-key.bin
    ../native8 12 0 26 >plain.log
    ../native8 12 0 26 --returns 8 >extra8.log
    python3 "$u/long_pages.py" >pages.log
    for log in plain extra8 pages; do cmp "$log.log" "$u/results/long23-$log.log"; done
)
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.LongList Fto)
```

### Spatial extension and GPU returns

Repeat the spatial loop for min14 and min15 with the same depth-fifteen
database. Run the following checks from data/upper. The two CUDA binaries
use the open-jump and partial-output options described above.

```sh
python3 -B "$u/check_spatial.py" 15 | diff - "$u/results/spatial15.log"
for run in 9-16 10-12 10-13 10-14 10-15 10-16; do
    n=${run%-*}
    d=${run#*-}
    "./orbit$n" "$d" >"orbit$run.log"
    file="open-orbit$n-repeat-away-counts$d-96.bin"
    shasum -a 256 -c "$u/results/orbit$run.sha256"
    python3 "$u/families.py" "$file" >"orbit$run-families.log"
    cmp "orbit$run-families.log" "$u/results/orbit$run-families.log"
done
python3 "$u/partial_check.py" point16 open-orbit9-repeat-away-counts16-96.bin | diff - "$u/results/point16-partial16.log"
python3 "$u/check_census.py"
```

### Transposed uniform test

In data/upper, use the uniform15.log sample and the nine-turn prefix
fifteen and sixteen counts. Build on the GPU machine as appropriate.
The planner writes a little-endian file with the failure union, the
960 inverse corners and a plan for each slot. Its contents are independent
of the runtime timings. The direct Rust sieve uses streamed residues.
For a batch of at least 100 plans the exporter loads the full checked table.

```sh
nvcc -std=c++17 -arch=sm_86 -O3 "$u/uniform_gpu.cu" -o sieve
awk '$1=="pilot" || ($1=="sample" && $2 ~ /^[0-9]+$/) {print $2}' uniform15.log >pilot.slots
for n in 15 16; do
    db="open-orbit9-repeat-away-counts$n-96.bin"
    "$bin/uniform" --db "$db" --refine --slots pilot.slots >"sieve$n-original.log"
    "$bin/uniform" --db "$db" --plans "uniform$n.plans" --slots pilot.slots >"plans$n.log"
    for mode in cpu audit fast; do
        ./sieve "uniform$n.plans" "$mode" >"sieve$n-$mode.log"
    done
done
python3 -B "$u/check_uniform.py" | diff - "$u/results/check-uniform.log"
python3 -B "$u/uniform_blocks.py" --until 1 | diff - "$u/results/block0.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Transposed Fto)
```

For split machines transfer only the plans to the GPU and return its
text logs. The CPU mode also builds with a C++17 compiler and -x c++.
For a block run, supply --remote host:/absolute/workdir containing sieve.
Use --audit to recount completed blocks without rerunning the GPU.

### Retest compact residual pairs

After rebuilding both binaries, the following commands compare all
pilot residuals with the independent Rust counts and extend the block run.

```sh
./sieve uniform15.plans capture sieve15-fast.log 100000 pilot15.pairs
"$bin/uniform" --pairs pilot15.pairs >pilot15.capture
cmp pilot15.capture "$u/results/pilot15.capture"
python3 -B "$u/uniform_blocks.py" --first 1 --until 2
python3 -B "$u/uniform_blocks.py" --audit --until 2 | diff - "$u/results/blocks01.log"
python3 -B "$u/refine_blocks.py" --until 2 | diff - "$u/results/refine01.log"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.Refinement Fto)
```

For remote refinement use the same --remote directory as the previous
run with a current copy of the CUDA executable named stream. The
separate executable allows concurrent work with an earlier sieve build.

### Two thirteen-turn anchors

From data/upper with the same seven/new13-1-11.bin as for the H pages,
regenerate the paired witnesses and their subset certificates.

```sh
python3 -B "$u/two_anchor.py"
python3 -B "$u/duo_census.py"
(cd "$root/lean" && LEAN_NUM_THREADS=1 lake build Fto.DuoCensus Fto)
```

### Shallow descent audit

Use cover.bin and mask0.bin from the projection run above. From the
repository root run the C++ checker, then the CUDA scan on a
little-endian host. The scan needs about 2.85 GB of available device
memory. It writes a 2,063,846,400-byte ranks.bin in the working directory.

```sh
c++ -std=c++17 -O3 -Wall -Wextra -Wpedantic upper/check_actions.cpp -o data/upper/check-actions
data/upper/check-actions data/upper/cover.bin
cp upper/results/targets.txt data/upper/
nvcc -std=c++17 -O3 -arch=sm_86 upper/descent.cu -o data/upper/descent
cd data/upper
./descent
sha256sum cover.bin mask0.bin targets.txt ranks.bin
```

The input tables are checked separately by check_actions.cpp. The scan
then looks for one downhill move per shallow slot, including those
initialized by CPU searches. It does not need shortest-path optimality
or the label masks. The 32-bit word at row q packs eight slots 8q to
8q+7 in increasing nibble order. Device memory and timings can vary.
Compare the twelve layer counts, the three set checks, failures and
hashes to [the recorded run](results/descent.log).

For an independent cross-check of all search residues, retain the
128-byte header of the CPU phase1.bin and run the following from
data/upper with a fresh destination. The header supplies the solver
checksum and counts. The entire body is reconstructed from ranks.bin,
with two bits per slot. The [comparison](results/pack-ranks.log)
requires a SHA-256 match against the original complete CPU output.

```sh
head -c 128 phase1.bin >ranks.head
python3 -B ../../upper/pack_ranks.py ranks.head ranks.bin reconstructed.bin
cmp phase1.bin reconstructed.bin
```

### Score the same witnesses at 22 and 23

Starting in data/upper, use the relative.bin and anchors.bin from the
original search and the depth-16 files from the nine- and ten-turn return runs.
Retain the partial file next to its corresponding counts file. The input
log from families.py supplies a separate check of the 22-turn totals.
Use Python 3.10 or newer with assertions enabled.

```sh
u=../../upper
nvcc -O3 -std=c++17 -arch=sm_86 "$u/rescore.cu" -o rescore
for n in 9 10; do
    shasum -a 256 -c "$u/results/orbit$n-16.sha256"
    ./rescore relative.bin anchors.bin "open-orbit$n-repeat-away-counts16-96.bin" >"rescore$n.log"
    cmp "rescore$n.log" "$u/results/rescore$n.log"
    python3 -B "$u/check_rescore.py" "rescore$n.log" | diff - "$u/results/rescore$n-check.log"
done
```

Depth 17 in this log denotes absence of a retained witness through 16.
The scan tests up to 96 retained witnesses per partially covered key.
A complete key is carried forward from the original 22-turn classification.
Its witnesses are absent from the partial file, so independent verification
of every such solution requires additional evidence or a new computation.

### Physical edge routing

From the repository root, prepare the masks with C++17. The existing
cover.bin and ranks.bin are needed for the direct example and the row
check respectively. Generating the 21 primitives only needs the native
tables in this repository. Allow roughly 500 MB for all 22 networks.

```sh
d=data/upper/bitroute
mkdir -p "$d"
c++ -O3 -std=c++17 upper/edge_route.cpp -o "$d/net"
"$d/net" data/upper/cover.bin 0 0 "$d/c0m0.bin"
for k in $(seq 0 4); do "$d/net" gen "$k" "$d/gen$k.bin"; done
for m in $(seq 0 15); do "$d/net" turn "$m" "$d/turn$m.bin"; done
(cd "$d" && shasum -a 256 -c ../../../upper/results/edge-route.sha256)
(cd lean && LEAN_NUM_THREADS=1 lake build Fto.BitPrimitive Fto.RouteInput Fto.RowScan)
(cd lean && LEAN_NUM_THREADS=1 lake env lean Trials/EdgeRoute.lean)
```

Each file has 43 stages in forward application order, each a four-byte
distance and 524,288 mask bytes, least significant byte first. All live
lanes precede the padding to 2^22. A set bit marks the lower endpoint
of a swap. The generator simulates the route on all 4,194,304 labels.
The proof checks the masks and the physical action independently.

To check the 21 reusable generators and deduce all centre-dependent
transitions, build their optional modules in order. The script places
compiled objects in data/upper/bitroute/lib. With --start use only an
unchanged checkout and unchanged input files from the same run. A
clean replay starts at zero.

```sh
(cd lean && LEAN_NUM_THREADS=1 lake env python3 -B ../upper/edge_trials.py)
```

To reproduce the external rank check for centre zero, start in data/upper.
The rank file hash is in results/descent.log. Every byte of the two
selected rows must round-trip through the packed representation.

```sh
python3 -B ../../upper/plane_rows.py 0 135 | diff - ../../upper/results/edge-rows.log
python3 -B ../../upper/row_witness.py 0 | diff - ../../upper/results/edge-row0.log
```

### Short alternate pages and the rank-ten domain

From the repository root, after recreating seven/new13-1-11.bin, run
the short-page generator. The signed-off totals can also be checked by
building the committed files directly.

```sh
python3 -B upper/short_paired.py
(cd lean && LEAN_NUM_THREADS=1 lake build Fto)
```

Use the existing files for the first 137 contiguous blocks, the two
raw exception lists and ranks.bin. Run in data/upper. The first command
reconstructs the stage ledgers. The second compares all completed rows,
emitting only three examples for Lean. These files contain data and
supply no assumptions to the kernel. The coverage proof for the given
masks is separate from proving the solution attached to each set bit.

```sh
python3 -B ../../upper/rank_checkpoint.py --until 137 --recheck | diff - ../../upper/results/checkpoint136.log
python3 -B ../../upper/deep_rows.py --until 137 --trial 0 135 239 | diff - ../../upper/results/deep136.log
(cd ../../lean && LEAN_NUM_THREADS=1 lake env lean Trials/DeepRows.lean)
```

### First verified descent row

After generating and checking the primitives, retain their local compiled
objects and the sixteen lower-neighbour files from row_witness.py. Run
from the repository root.

```sh
python3 -B upper/row_trial.py
cd lean
LEAN_PATH="$PWD/../data/upper/bitroute/lib" LEAN_NUM_THREADS=1 lake env lean Trials/RowZero.lean
```

The individual move checks bound the size of each kernel evaluation.
Reducing the entire 16-move scan in a single kernel invocation caused
heavy swapping in a trial on a 16 GiB machine.

### Independent sticker and jump audits

After generating anchors.bin, relative.bin, the short returns and both
orbit-jump tables, use the pinned solver dependency from the release
build. These checks run entirely on the CPU.

```sh
cd upper
rlib=$(ls target/release/deps/libomelettehedron-*.rlib | head -1)
for test in audit_anchor_steps audit_jumps; do
    rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 \
        -L dependency=target/release/deps --extern omelettehedron="$rlib" \
        "$test.rs" -o "../data/upper/$test"
done
cd ../data/upper
export RAYON_NUM_THREADS=1
./audit_anchor_steps | diff - ../../upper/results/audit-anchor-steps.log
for n in 9 10; do
    ./audit_jumps "$n" | diff - "../../upper/results/audit-jumps$n.log"
done
```

### Checking contiguous descent rows

From lean/ with the primitives available as above, check the input
hashes of the first ten additional rows. The second command overlaps
preparation of one row with kernel checking of the previous one.

```sh
set -e
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/scan_rows.py --first 1 --until 3 >../data/upper/bitroute/run1.log
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/scan_rows.py --first 3 --until 11 --pipeline --reserve-gib 10 >../data/upper/bitroute/run3.log
awk '{print $1,$2,$3,$4,$5}' ../data/upper/bitroute/run{1,3}.log | diff - <(head -10 ../upper/results/row-inputs.log)
```

The digest includes the four bit planes for the source row, then those
of its other distinct neighbours in ascending order, then the sixteen
comparison masks in move order. Rows are cached by source and input
digest. The two worker directories reuse mask files, so to check a
particular source file again regenerate its masks by running its row.
Use a fresh cache after changing the toolchain or imports. The default
keeps the check logs. Add `--retain` to save the individual compiled
row theorems for import. A row theorem applies to a table agreeing with
the listed rank inputs. A list of successful checks alone does not
provide a single global Lean theorem.

#### Optional acceleration of input preparation

To replace just the Python bit swaps, compile the native helper locally
on a little-endian host. From the repository root:

```sh
mkdir -p data/upper/fast-prep
cc -std=c11 -O3 -fPIC -shared upper/fast_prepare.c -o data/upper/fast-prep/route.so
cd lean
LEAN_NUM_THREADS=1 lake env python3 -B ../upper/scan_rows.py --first 63 --until 71 --pipeline --native
```

The source and destination rank planes still come from the same input.
Each move still gets its own Lean kernel comparison. Preparation time
also includes compiling any previously unseen neighbouring rank rows.
The checked input digests for the first 70 rows are recorded in
[row-inputs.log](results/row-inputs.log). For the ten-row reproduction
above use just the first ten lines of that log.

### GPU primitive and relative table checks

Compile the GPU check on the CUDA host against the same source as the
sieve. Its renamed, unused main may trigger a return-type warning.
Use any standard depth-16 short plan file with the 78,975-element union.
The log includes the hashes for the particular r0 run and executable.

```sh
nvcc -std=c++17 -arch=sm_86 -O3 "$u/audit_q8.cu" -o audit_q8
./audit_q8 r0.plans
sha256sum "$u/audit_q8.cu" "$u/uniform_gpu.cu" q8 r0.plans
```

Build the Rust verifier in upper/ with the pinned release dependency.
The relative check needs only relative.bin as data. It reconstructs
corner action from face turns in the sticker model.

```sh
rlib=$(ls target/release/deps/libomelettehedron-*.rlib | head -1)
rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 \
    -L dependency=target/release/deps --extern omelettehedron="$rlib" \
    replay_orbit.rs -o ../data/upper/replay-orbit
cd ../data/upper
RAYON_NUM_THREADS=1 ./replay-orbit --relative relative.bin | diff - ../../upper/results/relative-audit.log
```

### Fixed corners and physical completion

From the repository root with the short r0 plan block available, run

```sh
python3 -B upper/frame_words.py
python3 -B upper/corner_span.py
python3 -B upper/deep_layout.py
git diff --exit-code -- lean/Fto/{Frames,CornerSpan,DeepLayout}.lean
(cd lean && LEAN_NUM_THREADS=1 lake build Fto)
```

The fixed column header is 11,520 bytes with SHA-256
`3a36ec98351737d57fb2534961ada85a4126e0ecdf62e87326e57114d62e4b2f`.
The generator reindexes the solver's B sites in native order. Kernel
checks cover the 11,520 decompositions, the mutual inverses, and the
position and colour composition laws. The generators are untrusted.

From data/upper with the release uniform binary, run

```sh
python3 -B ../../upper/sample_uniform.py --first 0 --until 32 | diff - ../../upper/results/sample32.log
```

Change the bounds to check other completed blocks. Use `--flat` when
the raw GPU files are directly in the working directory. The CPU
reconstruction uses the same physical solver data and computes the
intersections independently of CUDA. This is a sample check.

### The nonzero long rings at thirteen turns

After preparing long23 and native-key.bin as above, use the current
key_search executable. From data/upper run

```sh
python3 -B ../../upper/long13.py | diff - ../../upper/results/long13-setup.log
cd long13
u=../../../upper
../key_search 13 12 26 --new13 8 >new13.log
diff -u "$u/results/long13-new13.log" new13.log
python3 -B "$u/long13_pages.py" | diff - "$u/results/long13-pages.log"
python3 -B "$u/long_merge.py" | diff - "$u/results/long13-merge.log"
cd ../../../lean
LEAN_NUM_THREADS=1 lake build Fto.PairedCensus Fto.RouteAction Fto
```

The 143 anchor pages and 285 merge pages are checked in ordinary Lean
modules. A build from the checked-in certificates needs no search files.

### Native entrance check and header reconstruction

The solver trace is only a word finder. Rebuild the first block and the
pinned Cargo project as above. To reproduce the physical Lean certificate
for slot 31, run from the repository root.

```sh
set -e
cd upper
rlib=$(ls target/release/deps/libomelettehedron-*.rlib | head -1)
rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 \
  -L dependency=target/release/deps --extern omelettehedron="$rlib" \
  route_trace.rs -o ../data/upper/route-trace
cd ../data/upper
./route-trace 31 >route31.txt
python3 -B ../../upper/route_page.py route31.txt uniform-runs/r0.plans >Slot31.lean
diff -u ../../lean/Fto/Slot31.lean Slot31.lean
cd ../../lean
LEAN_NUM_THREADS=1 lake build Fto.Slot31 Fto
```

The entry payload uses 69 bits per lift. From low to high it stores
a ring ID in 5 bits, a ring shift in 7, a frame in 4, an index into
the 24 relabellings in 5, and twelve four-bit tip indices. The kernel
checks the maps, the ten-move budget and the normalized shape over all
81 lifts. The list of routes is explicit. Regeneration against the plan
connects these constants to the externally stored gathers.

With the depth-16 database, anchors and block files in data/upper:

```sh
python3 -B ../../upper/audit_headers.py --until 281
```

This check enumerates balanced colourings by subsets. It reconstructs
all 24 site and colour actions from the native symmetry tables and
matches each to exactly one action in the solver file. It compares
the full set of failure words in rank order and the 960 inverse corner
columns against the beginning of every plan. This is complementary to
the block ledger, which checks the variable-size per-slot records.

### One check per word

Regenerate the compact version after the preceding slot 31 example.
Run at the repository root:

```sh
python3 -B upper/compact_route.py --labels | diff - lean/Fto/RouteLabels.lean
python3 -B upper/compact_route.py data/upper/route31.txt data/upper/uniform-runs/r0.plans | diff - lean/Fto/Fast31.lean
(cd lean && LEAN_NUM_THREADS=1 lake build Fto.Fast31 Fto)
```

The theorem `Fto.Physical.sameEntrancePlan` checks equality with the
original plan and label tables. Word generation can use the simpler
test in the external verifier below. The compact generator intentionally
keeps the earlier search order to allow an exact comparison.

### Standalone replay of ten-turn words

From the repository root, with the same release library as above:

```sh
set -e
python3 -B upper/route_inputs.py
cd upper
rustc --edition=2021 -O route_audit.rs -o ../data/upper/route-audit
rlib=$(ls target/release/deps/libomelettehedron-*.rlib | head -1)
rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 \
  -L dependency=target/release/deps --extern omelettehedron="$rlib" \
  find_routes.rs -o ../data/upper/find-routes
cd ../data/upper
RAYON_NUM_THREADS=1 ./find-routes 1 uniform-runs/a0-2.plans a0-2.routes uniform-runs/r0.plans r0.routes
./route-audit uniform-runs/a0-2.plans a0-2.routes uniform-runs/r0.plans r0.routes
```

The finder creates new output files. The checking command is repeatable.
From this directory, with all the inputs available on a Linux host,
the queue can issue the same checks in batches. Use `--plans .` for the
flat GPU layout, or set `--min-memory 0` on a non-Linux host.

```sh
python3 -B ../../upper/route_queue.py --plans uniform-runs --bin . --out route-certs --until 766
```

A route file stores five bytes per gather in plan order, high nibble
first. Each nibble specifies one face turn and the rotation returning
the reference corner to its initial orientation. Every move fixes this
corner, and the net rotations are immaterial. The verifier composes
the native pullbacks in lengths 4, 4, 2. It checks the projection on the
24 relevant sites and independently reads the corner and B permutations.
The first plan field stores the inverse of the first gather. Subsequent
fields store the first inverse composed with the next gather.

The native dictionary has exactly 447,120 entries. The generator expands
27 target words under all 288 class-preserving symmetries and all cyclic
edge labels. It compares this set with the inverse images of all 27
normalized rings under the same symmetries and all 81 shifts. The short
flag must agree at every entry. No corner, permutation table, phase-one
database or search code from the solver is linked into the checker.
The verifier assumes the header and slot lists are separately checked.
It certifies only the gathers actually stored in the two plan types.
The later pointwise and refinement searches and the GPU intersections
are separate computations.

### Sticker correspondence and grouped capture

Run from the repository root.

```sh
python3 -B upper/sticker_bridge.py
python3 -B upper/q8_order.py | cmp - lean/Fto/Q8Order.lean
(cd lean && lake build Fto.StickerBridge Fto.ScanFibre Fto)
```

### Complete and partial prefix recovery

Use the replay-orbit build above and run from data/upper on a CUDA
Linux host with the original orbit9 inputs. Both output directories
must be new. The second run uses the hashes of the frozen depth-16
database. The smaller first run is optional.

```sh
u=../../upper
for pass in TRACE_SCORES RECOVER_WORDS; do
    nvcc -std=c++17 -arch=sm_86 -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT \
      -DORBIT_LEN=9 -DOPEN_JUMP -DKEEP_PARTIAL -D"$pass" "$u/long.cu" -o "$pass"
done
nvcc -std=c++17 -arch=sm_86 -O3 "$u/check_orbit.cu" -o check_orbit
python3 -B "$u/orbit_replay.py" --source . --output trace12 --top 12
python3 -B "$u/orbit_replay.py" --source . --output trace16 --top 16
```

The first pass keeps the sorted score prefix needed across all 11,520
corner rows. A key with positive residual retains all occupied scores.
For a prefix of at most eleven moves, one word suffices by the shell
diameter. The second pass stores the selected slots using three 32-bit
occupancy masks per key. A single atomic operation chooses an entire
64-bit move string. The ORW1 stream starts with four little-endian
uint32 values for magic, key count, slot count and maximum depth.
Each key has a uint32 length followed by that many uint32 score and
uint64 word pairs. The low 20 bits of a score are the shift coordinate.
The high bits are the length. Read the used nibbles of the move word
from most to least significant.

The verifier reconstructs actions and checks the claimed endpoints,
including shell distances and relative corner products. The rescore
pass compares each partial score list and recomputes all nonempty
counts using the recovered witnesses. Only existence matters for a
positive certificate. No shortestness or exhaustive word generation
is assumed. The coverage of the key-to-position reduction remains a
separate mathematical obligation.

### Relating replay logs to the local plan files

Run in data/upper with the original uniform-runs files. For a complete
run omit both --until arguments and use the full manifest and the
concatenated sample logs in block order.

```sh
python3 -B ../../upper/audit_receipts.py routes ../../upper/results/route2.txt --until 2
python3 -B ../../upper/audit_receipts.py samples ../../upper/results/sample32.log --until 32
```

These commands recompute local plan digests, aggregate route counts
and the selected sample digests. They require the original verification
runs for the truth of the reports.

### Depth-16 replay on a second GPU

The [manifest](results/orbit16.sha256) gives the seven inputs, totalling
1,064,358,260 bytes. On a Linux host with CUDA, Rust, Python and a copy
of these files, use a fresh directory on the local disk. From the root
of the repository run

```sh
upper/run_orbit16.sh data/upper data/trace-benchmark sm_90
```

Use sm_86 on the 3050. Save run.log and trace16/words.bin. The script
checks the source hashes, times compilation, recomputes the frozen counts,
recovers the words, replays their actions on the CPU and rescores on the
GPU. Count the run only if every command exits successfully and the log
ends with verified depth 16, the wall time and the timestamp. The wall
time excludes provisioning and input transfer. This tests the witness
database, one of several requirements of the upper bound.

### Opposite face class and direct certificates

In the repository root run the following commands with the completed
blocks, rank table, route dictionary and solver tables in data/upper.
A second run may select different solution words. Keep the original
TSV for exact regeneration of the Lean file.

```sh
cargo build --manifest-path upper/Cargo.toml --locked --release --bin opposite --bin solve-list
cd data/upper
u=../../upper
python3 -B "$u/pointwise.py" --until 417
RAYON_NUM_THREADS=1 "$u/target/release/opposite" pointwise417.starts both417
python3 -B "$u/opposite_check.py" pointwise417.starts both417
n=$(wc -l <both417.txt)
"$u/target/release/solve-list" both417.txt "$(( $(date +%s) + 3600 ))" 0 "$n" --rescue "$n" "$n" >both417.tsv
python3 -B "$u/point_cert.py" both417.starts --tsv both417.tsv --lean ../../lean/Fto
cd ../../lean
lake build Fto
```

The .shallow records store the source slot, original 72 stickers, opposite
slot, projected target ID, entrance length and fixed-frame moves. The
independent checker ignores the two new numeric IDs, applies the moves
in the native model and exchanges the face classes. It compares the
resulting 24 sites with the dictionary and checks disjoint, exhaustive
membership in the original input. The earlier PointTrial is a 512-word
test of the packing code, outside the count of 333.

For an independent check of the lift tables follow the commands at the
top of audit_lift.rs. The CPU reference implementation of fast and capture
can be built with
`c++ -std=c++17 -O3 -x c++ upper/uniform_gpu.cu -o data/upper/sieve-cpu`.
Use a small batch for cross-checks.

### Mixed finish catalogue and further pointwise batches

From data/upper, after the 14-turn search and the two 13-turn catalogues,
run the generator and check the replacement for the original paired count.

```sh
python3 -B ../../upper/mixed_census.py
(cd ../../lean && lake build Fto.MixedVerified Fto)
python3 -B ../../upper/audit_receipts.py routes ../../upper/results/routes417.txt --until 417
python3 -B ../../upper/audit_receipts.py samples ../../upper/results/samples448.txt --until 448
```

After reproducing both417 as above, continue the opposite-side check on
new batches. Use the actual stop time as the Unix timestamp. The worker
collects new residuals in input order, then independently replays the
combined previous and new entrances and direct solutions.

```sh
python3 -Bu ../../upper/opposite_queue.py --from-checked 417 --until 449 --cutoff "$(( $(date +%s) + 3600 ))"
```

### All shallow slots and the two-sided rank matrix

From the root, on a little-endian system with ranks.bin and joint.bin,
run the following. The first command checks the frozen rank file itself.

```sh
(cd data/upper && grep '  ranks.bin$' ../../upper/results/descent.log | sha256sum -c -)
c++ -std=c++17 -O3 -pthread upper/native_descent.cpp -o data/upper/native-descent
data/upper/native-descent data/upper/ranks.bin 3 | diff - upper/results/native-rank.log
cargo build --release --locked --manifest-path upper/Cargo.toml --bin uniform-mass
cd data/upper
../../upper/target/release/uniform-mass --matrix | diff - ../../upper/results/matrix.log
python3 -B ../../upper/thin_slots.py --low 1 --high 15
python3 -B ../../upper/rank_checkpoint.py --until 766 --recheck --wait 1500
python3 -B ../../upper/deep_rows.py --until 766
```

The thin comparison requires full32 in the current directory or the
same remote option as the all-shape pass. Compare athin1-15.left to
the first fifteen entries of RareSlots.lean. The recheck can follow
an active computation. It waits for each completed group and compares
the reconstructed results without changing the source ledgers.

### Two-sided word replay

From the repository root, audit the archived physical residuals and
replay the words from the committed Lean sources without any GPU files.

```sh
python3 -B upper/check_flexible.py upper/results/flexible481.gz --until 481 \
    --ledger upper/results/ledger481.txt | diff - upper/results/flexible481.log
(cd lean && LEAN_NUM_THREADS=1 lake build Fto)
```

The archive contains the raw .starts rows from each group, preceded by
the group tag and byte count. The ledger is the residual line per group
from the all-shape reports. The Python check compares the source hashes,
keeps the first copy of each 72-sticker start in input order and checks
every resulting state against its Lean lane. The Lean proof checks the
solutions and budget in the kernel. The correspondence to the original
sieve files is checked outside Lean.

To reproduce the variable-split experiment from data/upper, use the ORW1
file from the second GPU run, the completed groups, and both481.shallow
from opposite_queue.py. Override the trace path to match the run directory.

```sh
set -eu
u=../../upper
export RAYON_NUM_THREADS=1
trace=../trace-benchmark/trace16/words.bin
counts=open-orbit9-repeat-away-counts16-96.bin
cargo build --locked --release --manifest-path "$u/Cargo.toml" --bin anchors --bin replay-orbit
"$u/target/release/replay-orbit" --relative relative.bin
"$u/target/release/replay-orbit" --depth 16 "$trace"
"$u/target/release/anchors" --point-replay --either both481.shallow "$counts" "$trace" \
    pointwise481.starts >choice481.tsv
python3 -B "$u/point_cert.py" pointwise481.starts --tsv choice481.tsv
python3 -B "$u/shorten_points.py" choice481.tsv "$u/results/rescue481.tsv" >tight481.tsv
python3 -B "$u/point_cert.py" pointwise481.starts --tsv tight481.tsv --flexible --lean ../../lean/Fto
python3 -B "$u/check_flexible.py" --until 481 --pack replay481.gz --ledger "$u/results/ledger481.txt"
(cd ../../lean && LEAN_NUM_THREADS=1 lake build Fto)
```

A fresh solve-list search can replace the archived rescue file. Give
shorten_points.py a new output path in place of the archived TSV and
add --cutoff with an absolute Unix timestamp. Word choice may vary. The
script requires every 32-turn entry to have a strictly shorter replacement.
The --test mode of anchors permits partial results and must be omitted.

### Thirty-one turns on the original catalogue

The committed proof can be checked without the search inputs.

```sh
(cd lean && LEAN_NUM_THREADS=2 lake build Fto.Certified31 Fto)
```

For a fresh search, use the depth-16 ORW1 trace and ranks.bin from the
previous sections. The random pilot intentionally emits only starts with
both ranks at least nine. The second and third tests require the physical
lists from the earlier direct certificates and the deep32 transfer.

```sh
set -eu
cargo build --locked --release --manifest-path upper/Cargo.toml --bin anchors
cd data/upper
export RAYON_NUM_THREADS=1
u=../../upper
bin="$u/target/release/anchors"
trace=../trace-benchmark/trace16/words.bin
"$bin" --probe31 "$trace" 1048576 3102 >probe31.tsv 2>probe31.log
python3 -B "$u/check_probe31.py" probe31.tsv --count 285640
cat extended.txt remaining.txt >probe31-thin.txt
"$bin" --probe31 "$trace" --file probe31-thin.txt >test31-probe31-thin.tsv
python3 -B "$u/check_probe31.py" test31-probe31-thin.tsv --original
"$bin" --probe31 "$trace" --file deep32-left.txt >test31-deep32-left.tsv
python3 -B "$u/check_probe31.py" test31-deep32-left.tsv --input deep32-left.txt
python3 -B "$u/tighter.py" test31-probe31-thin.tsv
(cd ../../lean && LEAN_NUM_THREADS=2 lake build Fto)
```

The count-only test verifies distinctness and solutions. Compare the
digest with the published receipt to check reproducibility of the draw.
The two physical lists are checked in order. A search exit code of zero
alone is insufficient. Check the replay counts and the Lean build.

### Complete rank-ten run on one H200

This run starts from the [17 frozen inputs](results/run32-inputs.sha256).
The descent program writes a new rank table. The trace programs regenerate
the depth-16 target and word files. The 766 short plans and the first 561
blocks of earlier results are **checksums only** in the input kit. Neither
file set is accepted as the new result. See [the external proof boundary](STATUS.md).

Build the kit from a prepared checkout. The existing Cargo vendor directory
should contain the exact solver revision in Cargo.lock and its dependencies.
If needed, create it as follows, starting at the repository root.

```sh
mkdir -p data/upper/remote-src/.cargo
cargo vendor --locked --manifest-path upper/Cargo.toml data/upper/remote-src/dependencies \
    > data/upper/remote-src/.cargo/config.toml
# The extracted workspace places dependencies at its root.
sed -i.bak 's|directory = "data/upper/remote-src/dependencies"|directory = "dependencies"|' data/upper/remote-src/.cargo/config.toml
cp upper/results/targets.txt data/upper/targets.txt
bash upper/pack32.sh
```

Transfer the printed archive and verify its SHA-256 before extracting it
into a fresh private directory on an x86-64 Ubuntu NVIDIA CUDA image.
The build targets sm_90. The machine needs nvcc, g++, Python 3.10 or
later, GNU tar, zstd, curl, flock and GNU coreutils. The fresh runner
checks the memory, CPU and disk budget, installs pinned Rust and Lean
toolchains locally, then uses Cargo offline. Choose a wall-time cap for
the rental. For example, on the remote host inside the private directory

```sh
umask 077
tar --zstd --no-same-owner -xf /path/to/production32.tar.zst
nohup setsid timeout -k 20s 110m bash upper/run32.sh >run.log 2>&1 </dev/null &
tail -f run.log
```

The timeout only limits computation. The user must separately release a
rented instance. Keep the numerical outputs until an independent machine
has verified the evidence archive.

* [build32.sh](build32.sh) compiles the GPU passes and the separately
  implemented native checkers. [prepare32.py](prepare32.py) publishes
  CPU plans atomically. [census32.py](census32.py) pipelines two CUDA passes
  with exact CPU refinement, then runs all shapes on short-family misses.
  The first group must match the earlier run before later groups proceed.
* [stage32.sh](stage32.sh) also runs the independent entrance-word search
  and replay, direct pointwise solution checks, header reconstruction,
  scalar samples and the complete raw receipt recheck. The [secondary
  pass](secondary32.py) recomputes all all-shape counts with full masks
  and no corner reordering. [check_starts.rs](check_starts.rs) compares
  every decoded depth-ten centre and edge representative to the native
  chart. The route table is reconstructed separately from the Lean model.
* For live progress inspect `logs/census.run`, `logs/checkpoint765.log`,
  `logs/routes.run` and `logs/*.exit`. Block numbers in `group A-B` are
  half-open. A completed GPU block can still need refinement. The final
  group ends at 766 and includes a shorter last block.
* The focused Lean target is `Fto.Trapezoid`. Splitting
  [SingleSideCore](../lean/Fto/SingleSideCore.lean) from the optional
  [refinement bridge](../lean/Fto/SingleSide.lean) avoids pulling unrelated
  partial catalogues into this target. The same move and join theorems
  are retained. The separate target `Fto.CensusPoints` is generated only
  after direct solution replay.
* [evidence32.py](evidence32.py) refuses an incomplete run, checks
  per-file digests and every block, and creates `evidence32.tar.zst`.
  Verify its printed SHA-256 after transfer, then check
  `(cd evidence32 && sha256sum -c SHA256SUMS)` after extraction.
  This is an audit bundle with hashes for the larger raw files.
  [backup32.py](backup32.py) optionally saves every entrance word plus
  later raw refinements as the job progresses. Run it in `data/upper`.
  Earlier raw results and every short plan are assumed already preserved
  when using this incremental backup.

The original staged run reused the benchmark's wide trace executables,
then reran the Rust and CUDA witness checks with a fresh build. The clean
runner compiles the wide trace programs from source. For a new run, compare
both products with [the depth-16 digests](results/stage16.log). Timings
can differ. A count, a digest, or a successful Lean build alone does not
establish the upper bound.

To check a fresh evidence bundle against its original occurrence order,
from the staging root after the final run use

```sh
python3 -B upper/reconcile32.py --duplicates data/upper/uniform-runs > evidence32/duplicates.txt
python3 -B upper/reconcile32.py evidence32
(cd formal/lean && lake build Fto.Run32)
```

The second command uses the new Lean pages in the evidence directory.
The optional occurrence index supplements the archived files. The
published replay expects the original deterministic ordering of the blocks
and the frozen phase-two database. Timing fields will vary on other hosts.
