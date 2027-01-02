# Regular FTO verification package

Download [the original release](FTO-23-proof.zip) or use the [root replay commands](../../docs/research/verify.md). The [two scrambles](RESULT.md) and [argument](argument.md) are also readable here. The release instructions below start inside the extracted `FTO-23/` directory.

Read `RESULT.md` for the two scrambles and run status. Read `argument.md` for the proof and assumptions. The physical turn alphabet is used in `playable.tsv` and `four.tsv`. The hex keys in the first column refer to a common internal orientation, which can differ from the displayed orientation of a scrambled puzzle.

## Replay without a GPU

From this extracted directory, run the following with Python 3.10 or newer. No third-party packages are required. The verification uses the standard library and does not run the saved GPU binary.

```sh
python3 -B verify.py
```

The replay validates the distribution manifest, rebuilds the model tables in memory, verifies the geometric move correspondence, checks the archived log and all historical receipts, compares the post-reboot receipts, checks the Lean table against its input, and replays physical solutions. It also checks the independent CPU search log and compares both sets of results. It never runs a packaged executable.

## Lean

The included project contains the dependencies needed here. Use the version in `lean/lean-toolchain`. See `lean-clean.log` for the clean build and printed axioms.

```sh
cd lean
LEAN_NUM_THREADS=2 lake build Fto.Bespin23
```

Look for the theorems `upperA`, `upperB` and `differentOrbits` in `Fto/Two23.lean`. The disjointness theorem in `Fto/Recorded23.lean` uses the actual recorded key list. The theorem `result` in `Fto/Bespin23.lean` names the two external hypotheses. `make_records.py --archive --check` under Python tests that the table in Lean exactly matches the historical record. Lean does not rely on a dummy axiom for a search result.

## Search records

- `baseline/compact22.tar.gz` contains the earlier complete computation, plans, raw receipts, original sources and GPU log. The SHA-256 is pinned in the audit. The original run uses pairs followed by unrestricted first suffix turns. `prior-physical.tsv` gives 11,516 physical solutions recovered from that archive.
- `baseline/post/` contains the fresh post-reboot plan, job inputs, code, and captured receipts. The Linux CUDA executable is included solely to check its plan digest. The replay never launches it. The two `edge_census` logs concern all even edge permutations and their transporters.
- `independent.cu` is a separate implementation. The inputs can be regenerated with `python3 -B model23.py`. `audit23.py` checks its full output against a complete baseline. A source file or preflight count by itself gives no negative-search evidence.
- `SHA256SUMS` lists every distributed content file except itself.

## Optional CUDA version of the independent search

The separate search ran on the CPU as described below. This alternative requires a CUDA machine with an RTX 3050 or equivalent and sufficient free graphics memory. Start from an extracted working copy. Write to a new filename to keep the included results intact.

```sh
nvcc -O3 -std=c++17 -arch=sm_86 independent.cu -o check22
./check22 > recomputed.log 2> recomputed.err
mkdir prior
tar -xzf baseline/compact22.tar.gz -C prior data/d22
python3 -B audit23.py --baseline prior/data/d22 --search recomputed.log
```

The displayed search result depends on ordinary assumptions of correct hardware and native execution. Replaying saved evidence is different from redoing the large search.

## Bespin CPU cross-check

The CPU search uses the independent move order and product construction described in `argument.md`. It inserts up to four bits in a 64-bit word for each filter query and checks every insertion after construction has finished. The surviving forward branches continue by depth-first traversal. The files `cpu-inputs.sha256` and `cpu-outputs.sha256` tie the original Linux binary, sources, input and output to the run. The supplied binary is for comparison only.

To repeat the CPU search, use a 64-bit Linux machine with GCC and OpenMP. Bespin used seven threads with at least 18,000,000 KiB of memory available at launch. Use a new executable name to keep the archived files intact.

```sh
g++ -std=c++17 -O3 -march=native -fopenmp cpu22.cpp -o new-cpu22
OMP_NUM_THREADS=7 ./new-cpu22 > new-cpu.log 2> new-cpu.err
python3 -B audit23.py --baseline baseline/compact22.tar.gz --search new-cpu.log
```

The included source imports the common index builder and renames its host-only test entry point. The unused test entry can trigger a missing-return compiler warning. The search uses the main function in cpu22.cpp.
