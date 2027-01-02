# Do hard upper-bound cases lead to optimal 24-turn FTO positions?

**Stop this sampling strategy.** Every one of the 128 positions in this pilot
has a replayed solution in at most 23 turns. Lean checks this on the original
128 positions and their symmetry images. The witness lengths are 10 at 21,
40 at 22 and 78 at 23. These are upper bounds. The pilot leaves the
worst-case bounds for regular FTO unchanged.

## Held-out comparison

Each row contains 24 positions. The four middle columns count positions
still lacking an answer through 23 after each fresh search. Only timeouts
advance. Both arms received the same stopping rule and budgets.

| Source and arm | 1 s | +3 s | +8 s | +45 s | Total worker seconds | Million search nodes |
|---|---:|---:|---:|---:|---:|---:|
| 31 first-route misses | 2 | 0 | 0 | 0 | 9.88 | 368 |
| Matched controls | 10 | 1 | 0 | 0 | 38.90 | 1,385 |
| 32 long witnesses | 6 | 2 | 2 | 0 | 54.56 | 1,877 |
| Matched controls | 6 | 3 | 0 | 0 | 41.21 | 1,334 |

For 31, only the case timed out in one pair and only the control in nine
pairs in the first second. The difference in timeout rates was **−33.3
percentage points**. The descriptive 95% block bootstrap interval was
−54.2 to −12.5 points. The 32 group had three discordant pairs in each
direction, a difference of **0 points** with interval −15.0 to +17.4.
For cumulative search seconds per position the respective differences
were −1.21 (−2.14 to −0.37) and +0.56 (−1.13 to +2.92).

These intervals resample intact pairs by edge family for 31 and intact
projected slots for 32, using 10,000 draws, seed 24 and pair-weighted
means. Only seven slots contributed to the 32 holdout. The pilot is
exploratory, the retries were adaptive and a timed search varies with load.
These intervals describe sampling variation inside the selected frame.
They cannot rule out rare optimal 24s elsewhere. All-zero comparisons
have no useful empirical bootstrap interval.

The first eight pairs per source formed the development set. At one second,
the 31 group had 4 timeouts against 2 controls and the 32 group had 1
against 4. Neither development comparison reproduced on holdout. Across both
folds, the 128 → 35 → 8 → 2 → 0 search used **190.34 single-worker
seconds** (6.36 billion reported nodes). This excludes setup, compilation,
warmups, model checks and the separate diagnostic below. Yield was **0
verified optimal 24s per search-hour** in every arm. Small denominators make
interim lead rates unstable. For example, after the 8 s pass the held-out
32 group still had two 24-turn constructions in 39.28 s, about 183 leads
per search-hour. Both fell to 22. No candidate is pending exact exclusion.

## Selection and checks

* **M** samples the original 475 full positions missed by the four first
  choices A9, B9, A10, B10. Later routes solved all 475. The indexed frame
  was 27,734 bases × 960 fixed-corner completions. For each selected miss,
  the control uses a different legal corner arrangement outside the complete
  list of misses on that same base. The warmup family was withheld.
* **P** joins 110,361 full starts to their verified words by exact sticker
  key. Of these, 35,352 had a recorded 32-turn solution. The 490 bases
  with both lengths across 16 slots permit a within-base comparison.
  Each control comes from the same catalogue and slot with a shorter
  recorded solution. Length here describes a recorded route.
* Both arms share all 48 noncorner stickers in each pair. Each source
  contributes 32 pairs. The frozen SHA-256 ordering uses seed
  `FTO-24-matched-v1`. All 64 selected edge classes are distinct,
  no slot or edge class crosses folds, and the 128 full-state orbits
  are distinct under 576 actions. The two earlier handoffs of 25 and 24
  positions were disjoint from this one, for 177 orbits in the union.
  The comparison is conditional on these bases, not representative of
  random FTO scrambles.
* The 15 deferred rank-ten slots are projections. The 73,203 unresolved
  long-finish rows concern a different 22-turn finish test. Counting either
  as missed 31-turn starting positions would change the experiment.
* A fresh single-worker search received only the 72 stickers, in randomized
  within-pair order. It used Omelettehedron at revision
  `199a29026d4630cc1fa867d7e6246ef08ff68825`, medium tables and a
  23-turn stopping threshold. It shares solver code with earlier work.
  No prior routes, previous incumbents, labels or membership flags were
  supplied. Every returned word is replayed with native 60-site maps and
  independent 72-sticker geometry. The timing data and selection are external
  to the Lean proof.

## The last two cases

P08H and P27H come from different held-out slots. Their verified 24-turn
scrambles are in `results/cases/` and `results/retired24.tsv`. The final
search found 22-turn answers in 9.17 and 6.11 s, respectively, which also
replay from these scrambles. All 29 positions that ever produced a 24-turn
incumbent are paired with shorter answers in the latter file.

A two-worker local 11+12 search on P08H tested 32 of 416,888 edge groups
at stride 13,027 starting at 1,739. The 16.31 s join visited 213,556,354
left and 53,549,853 right rows including repeated reads. This partial
receipt found no intersection in those groups. The 22-turn solution
demonstrates why a partial miss gives no lower bound. Full exclusions
became unnecessary for every target.

## Reproduce the evidence

From the repository or extracted kit, use Python 3.10+ with assertions
enabled and Lean 4.37.1. No GPU or pruning tables are needed for replay.

```sh
# Check the extracted kit, if using it
shasum -a 256 -c SHA256SUMS
python3 -B upper/enrichment24/sample.py
python3 -B upper/enrichment24/report.py
python3 -B upper/enrichment24/certificate.py
(cd lean && lake build Fto.Sliced Fto.Orbit && lake env lean ../upper/enrichment24/Pilot24.lean)
```

`Fto.Sliced.Enrichment24.noLower24` excludes a 24-turn minimum for
every listed lane and its generated orbit. Its dependencies are propext,
Classical.choice and Quot.sound. Python checks the link to the archived
inputs and ordered scramble list. `results/positions.tsv` has readable
scrambles and solutions. `sample.jsonl` preserves the source frame,
canonical orbit and deterministic choices. The standard native
`targets.tsv`, `answers.tsv` and empty `pending.tsv` work with the
single-target verifier. Native scrambles use the standard solved frame,
which may differ from the original by pure colour relabeling. Each move
is one hex digit. The human-readable words use the faces U R L F B BR BL D.

In a research checkout with the corresponding lower-bound tools one can
also verify the separate partial receipt and compare the three batches.

```sh
python3 -B lower/h200/single_target.py verify upper/enrichment24/results/join-P08H
python3 -B lower/h200/single_target_verify.py lower/h200/results/single-target lower/h200/results/single-target-peaks upper/enrichment24/results
```

## Repeat the timed screen

Use new output paths and medium tables in `data/upper/local-tables`.
The archive excludes the tables and optional single-target engine.
The original run used arm64 macOS and Rust 1.99.0. The SHA-256 hashes
of `ae-sym288-chiral.prun` and `cb-sym24.prun` were
`d6374455eb915c6aa1972f59e08e3aa725456003eba7b26b91f3524586b31840`
and `bb1ecb40b4eb981851250564b24d0f95f59e1a2bfe7a697d37ea07739dd87625`.
The saved stage logs use a dash for an empty final field. The summary
includes hashes of the original logs with the dash removed.

```sh
e=upper/enrichment24
w=data/enrichment24/repeat
cargo build --release --locked --manifest-path "$e/Cargo.toml" --target-dir "$w"
probe="$w/release/enrich24-probe"
python3 -B "$e/trial.py" "$w/a" --probe "$probe"
python3 -B "$e/trial.py" "$w/b" --probe "$probe" --prior "$w/a"
python3 -B "$e/trial.py" "$w/c" --probe "$probe" --prior "$w/a" "$w/b"
python3 -B "$e/trial.py" "$w/d" --probe "$probe" --prior "$w/a" "$w/b" "$w/c"
```

The paired results and interim lead rates for every stage are in
`results/summary.json`. Only a replayed short answer can retire a case.
