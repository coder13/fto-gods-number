# One directed opening slice

Fix first move 0, require the next seven moves obey the normal transition
table including the boundary, and end the opening on side A. Compose with
the same at-most-three interruption reverse index. No other opening is
credited. The 2,475 projected routes include seven with two interruptions.
Scaffold spellings do not set cost. The recovered B runs do.

    python3 -B global_checker_reverse3.py /tmp/eight039.tsv --first 0 --seven
    c++ -O3 -std=c++17 global_checker_probe_cost.cpp -o /tmp/count039
    python3 -B -c "from global_checker_complete3 import *; print(trial('/tmp/count039',False,Path('/tmp/eight039.tsv'),estimate=True))"
    python3 -B global_checker_eight_panel.py /tmp/eight039.tsv /tmp/eight039-added.tsv
    gzip -dc results/global-reverse3/eight0/added.tsv.gz | cmp - /tmp/eight039-added.tsv
    python3 -B global_checker_reverse3_proof.py /tmp/eight039-added.tsv /tmp/Eight039.lean
    cd ../../lean
    lake env lean -j1 /tmp/Eight039.lean

The estimator groups each seam-filtered pool by exact length. If the
sum of minimum lengths exceeds budget, skip. For a fixed omitted run
multiply counts for every other run and enforce that the omitted one
is the first longest. Charge one probe per choice of other runs with
at least one admissible omitted run, and as many products as completions.
Applies to up to three interruptions. In 66,699 allocations, 12,909
failed the minimum test. Predicted 1,315,721,226 products and 14,874,062
probes, both reproduced exactly. The earlier seven-turn control also
matched 7,832,809,725 and 52,469,626. This is work accounting only.

Projection 11.66s, optional preflight 2.43s excluding its compile,
panel 9.81s including compile, native scan 6.16s within it. Imports,
prior ledger loading and Lean separate. All 31,378 hits include the
control. Only the 6,481 frozen gaps can receive credit. After both-model
checks and packed Lean replay (propext, Classical.choice, Quot.sound),
924 additions by panel order 119,130,108,113,104,123,97,130. Lengths
20/21/22/23 have counts 3/24/136/761. Native set difference leaves
5,557 rows in left.txt.gz. No new complete families or global dedup.

## Companion forward slices

All three additional directed slices use the same frozen 6,481 gaps.
After 0 and 3, schedule 6 before 4 by increasing preflight probes.
Reproduce each with the commands above, replacing --first 0 by the
directed move and using distinct filenames. For each in order, run

    python3 -B global_checker_eight_union.py FIRST PREVIOUS ROUTES.tsv STANDALONE.tsv

Use (FIRST, PREVIOUS) = (3,0), (6,3), (4,6). The paths under eightFIRST
store the projected routes, standalone matches, added receipts after
prior slices, and cumulative left set. Decompress added.tsv.gz for
global_checker_reverse3_proof.py. Each incremental proof separately
passed Lean with propext, Classical.choice and Quot.sound.

| First | Project s | Predicted = measured probes | Panel s | Gross | Shared with prior | Added | Left |
|---|---:|---:|---:|---:|---:|---:|---:|
|3|6.46|8245216|5.34|598|93|505|5052|
|6|7.98|9371785|6.11|752|187|565|4487|
|4|6.19|13082380|9.89|932|331|601|3886|

Panel timings include compile and physical replay, excluding imports,
preflight, separate union and Lean. Exact native re-read verified for
all four that added = prior left intersect gross, and new left = prior
left minus gross. Multiplicities zero through four are 3886,2051,480,61,3.
An independent uniform placement model at these four gross sizes would
leave 3817.74. This comparison is descriptive only. No complete family.
