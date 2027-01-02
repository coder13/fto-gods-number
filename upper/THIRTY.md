# A 30-turn search on the original catalogue

The [CPU search and replay](results/thirty.log) found a word of at most
30 turns for each of the **157,254** original starts from the
[31-turn theorem](THIRTY_ONE.md). The words range from 20 to 30 turns,
with 91,518 of length 30. They need not be shortest. These selected lists
give no global bound.

| Sorted ranks | 10 + at most 20 | 11 + at most 19 | Unresolved |
| --- | ---: | ---: | ---: |
| 10, 10 | 83,128 | 0 | 0 |
| 10, 11 | 70,915 | 283 | 0 |
| 11, 11 | 0 | 2,928 | 0 |

The first pass tried up to three endpoints per eligible side at depth
10 and solved 147,480. For the other 9,774, including all 2,928 with
two rank-eleven sides, the second pass restarted with a limit of 16
and allowed depth 11. It solved 6,563 at depth 10 and 3,211 at depth 11.

[thirty.py](thirty.py) builds a private copy of [probe31.rs](probe31.rs).
For an entrance of length d, each stored prefix and its subgroup completion
must cost at most 30 − d together. The search starts at the smaller face-class
rank. At each depth it tries A then B, skipping any side whose rank is too
high. LIMIT caps visits to the finish set **per depth and side**. Repeated
endpoints can consume more than one visit. A miss has no lower-bound
implication.

The probe replays physical moves on all 72 stickers. A separate Python
check projects the original physical lists to 60-site states, checks the
two ordered SHA-256 digests against [the original Lean enumeration](results/words.log)
and rejects repeated states. For each reported word it requires exact
membership of the physical start, checks the move alphabet and length,
and replays it with [the native move and frame tables](../lean/Fto/Data.lean).
[check_probe31.py](check_probe31.py) additionally matched every merged start
in order against the actual Lean source. The [Lean generator](thirty_lean.py)
reuses 32,768 lanes from original batches already short enough and supplies
replacement words and frames for 124,486 lanes. It references only the
original batch starts. Generation and native replay are separate from the
Lean kernel build.

## Reproduction

Follow the [31-turn instructions](REPRODUCE.md#thirty-one-turns-on-the-original-catalogue)
for the original physical lists, ranks and depth-16 ORW1 trace. Its SHA-256
is `0ca6743dbbd0eb5f9e865701d5256fc03103b05c71a2425e25e917aefc8219e7`.
From the repository root on Linux, with a fresh output directory, run

```sh
set -eu
u=$PWD/upper
cd data/upper
export RAYON_NUM_THREADS=2
trace=../trace-benchmark/trace16/words.bin
cat extended.txt remaining.txt >thirty-starts.txt
python3 -B "$u/thirty.py" prepare thirty-build
cargo build --manifest-path thirty-build/Cargo.toml --locked --release --bin anchors -j 2
bin=thirty-build/target/release/anchors
probe() {
    LIMIT=$1 DEPTH=$2 nice -n 12 timeout 300 "$bin" --probe31 "$trace" --all-file "$3" >"$4" 2>"$4.log"
}
probe 3 10 thirty-starts.txt pass1.tsv
python3 -B "$u/thirty.py" verify thirty-starts.txt pass1.tsv --remaining left1
probe 16 11 left1 pass2.tsv
python3 -B "$u/thirty.py" verify thirty-starts.txt pass1.tsv pass2.tsv --merged thirty.tsv
python3 -B "$u/check_probe31.py" thirty.tsv --original
python3 -B "$u/thirty_lean.py" thirty.tsv ../../lean/Fto
(cd ../../lean && LEAN_NUM_THREADS=2 lake build Fto.Certified30)
```

### Optional table reduction

To limit network transfer, the actual run first enumerated the reference
keys reachable within each pass. This visits all permitted endpoints even
where the subsequent search exits on success. On a little-endian host,
the following replaces the full trace by a smaller ORW1 file for pass 1.
For pass 2 use LIMIT=16, DEPTH=11 and left1, again filtering the full trace.
Only the extraction needs access to the full trace.

```sh
LIMIT=3 DEPTH=10 "$bin" --probe31 --keys --all-file thirty-starts.txt >keys1
c++ -std=c++17 -O2 "$u/thirty_subset.cpp" -o thirty-subset
./thirty-subset "$trace" keys1 >w1.bin
LIMIT=3 DEPTH=10 "$bin" --probe31 w1.bin --all-file thirty-starts.txt >pass1.tsv 2>pass1.tsv.log
```
