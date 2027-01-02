# Reproducing the review

Start in `docs/review/` in a clean checkout. All commands start at the root of that copy unless a subshell changes directory. Use Python 3.10 or later with assertions enabled. Keep the project checkout and large solver tables separate. The package omits native executables, temporary product lists and compiled Lean dependencies. The recorded positive results do not require regenerating the searches.

## Replay with Python alone

```sh
python3 -B check_results.py
```

The compact replay checks the model, 11,520 corner rows, four complete solution ledgers, 8,739 earlier records and the frozen six-run length table. If the optional [full witness ledger](../research/data.md) is present, it also replays all 455,252 six-run words, checks the run restriction and compares every length. The saved output below predates this split. It checks disjointness of the 518,400 lifted body images. The selected 192-row comparison also uses the committed Pi panel in `lower/h200/center-fibers-audit/`. Compare with [standalone.log](audit/standalone.log). This checks the 60-site words. The Lean theorems and geometric sticker replays are separate checks.

The following use the included model, gradient data and search candidates. These scripts regenerate some reports in place.

```sh
(cd global-here && python3 -B count.py)
(cd upper-here && python3 -B forced.py)
(
  cd portfolio
  python3 -B pairs.py
  python3 -B check.py
  python3 -B robust.py
  python3 -B certify.py
  python3 -B control.py
  python3 -B adaptive.py
)
```

For a fresh C++17 generation of the per-palette counts and independent forced-predecessor enumeration, follow [upper-here/README.md](upper-here/README.md). The programs use unsigned 128-bit arithmetic. The portfolio optimizers are heuristic. Their saved candidates can be checked directly without running the optimization. The two optional C++ search programs read `input.txt` and `incidence.txt` on standard input, respectively.

## Check Lean with the FTO checkout

Set `FTO_DIR` to the project root containing `lean`, `lower/h200` and `upper`. The research snapshot used the checkout through `2d7c564c`, with local work in progress. Use Lean 4.37.1 and build the project's `Fto.Lower.GlobalRadius` library first if needed. The standard environment on the original Mac is shown here.

```sh
export FTO_DIR="$(cd ../.. && pwd)"
export FTO_H200="$FTO_DIR/lower/h200"
# Select the Lean toolchain from lean/lean-toolchain.
export LEAN_PATH="$FTO_DIR/lean/.lake/build/lib/lean"
lean -j1 portfolio/Transfer.lean
for s in 4 6 20 23; do
  python3 -B "$FTO_DIR/upper/construct23/external_family.py" --check "certificates/slice$s"
done
```

The importer reconstructs each proof from its ledger, checks the hashes, runs Lean and requires precisely the standard reported axioms for the family theorem. The archived results are in [result.log](certificates/result.log), [replication.log](certificates/replication.log) and [lean.log](portfolio/lean.log). To materialize proofs into a fresh empty output tree, the script `certificates/make.py` accepts slice numbers as arguments and refuses existing bundle directories. The included `certificates/slice*` bundles are ready to use.

## Regenerate the search with project dependencies

Use the environment above and Bash on a little-endian machine with a C++17 compiler. Allow several minutes. Work in a fresh copy because intermediate files are large. The saved direct-repair receipts can be replayed without the local Rust solver. Rerunning capped searches is optional and machine-dependent.

```bash
set -e
python3 -B global-here/count.py --build
bash family-here/reproduce.sh --cross-check
cp family-here/rebuild/*.bin family-here/
(
  cd tail
  cp ../family-here/tables.bin .
  c++ -O3 -std=c++17 edges.cpp -o edges
  c++ -O3 -std=c++17 ../family-here/join.cpp -o join
  python3 -B setup.py
  ./edges
  python3 -B run.py
  python3 -B verify.py
  python3 -B reuse.py
)
(
  cd panel
  cp ../family-here/tables.bin .
  python3 -B panel.py
  ../tail/edges
  ../tail/join {0..47}
  python3 -B replay.py
)
(
  cd replication
  cp ../family-here/tables.bin .
  python3 -B replicate.py --build
)
python3 -B audit/previous.py
python3 -B check_results.py
```

The comparisons use uncompressed content. The cross-check uses an alternative first-core reconstruction. The original pair's two-second trials are in `family-here/repair-2000.jsonl`. Without the two longer receipts the combined state is recorded in `tail/initial.json`. The script `tail/verify.py` includes all saved receipts, as does `replication/replicate.py`. In fresh directories without repair receipts the latter first writes `todo.json`, then `python3 -B repair.py 15000` can query the locally built target-cpu with its tables and `python3 -B replicate.py` incorporates the answers. The scripts never treat a timeout as a negative result.

The comparison `python3 -B audit/measure.py` additionally needs the Pi workspace, selected with `PI_PROJECT`. The input for the proposed exact decision is row `boundary1` of `lower/h200/results/global-checker-guard-boundary-cases.tsv`. Row `boundary0` is the positive control. The full decision was not run in this review.

## Earlier interval audits

Extract the [lower-bound archive](../../lower/proof23/FTO-23-proof.zip) into the repository’s `data/` directory first. The historical manifest comparison also needs Git history through revision `10ebc386`.

```sh
(cd "$FTO_DIR/data/FTO-23" && python3 -B verify.py)
(cd "$FTO_DIR" && python3 -B upper/reconcile32.py && python3 -B upper/stickers32.py)
python3 -B audit/check_release.py "$FTO_DIR"
```

[checksums32.log](audit/checksums32.log) records the historical manifest checked against a later checkout. [pinned32.log](audit/pinned32.log) records the full match against the original revision. The four native hypotheses of the global upper theorem remain explicit.
