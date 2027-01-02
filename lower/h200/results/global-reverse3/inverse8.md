# Reciprocal eight-turn panel audit

Starting set is the 846 unresolved rows from eight-merge16. The eight
local controls follow the probe price ordering. The separate dense
experiment matched the exact first three increment sets and the 657
remaining keys (eight-g/new-{2,5,b}.tsv and left-3.txt). Local production
was stopped during the next slice after e to prevent duplicate work.

    for b in 25b f470 e; do
      python3 -B global_checker_inverse_sweep.py $b /tmp/recip$b.tsv
      python3 -B global_checker_reverse3_proof.py /tmp/recip$b.tsv /tmp/Panel$b.lean
      (cd ../../lean && lake env lean -j1 /tmp/Panel$b.lean)
    done
    python3 -B global_checker_inverse_audit.py
    python3 -B global_checker_panel_family.py /tmp/panel039-next

Both 25b and f470 passed Lean separately in 189 and 163 row batches.
For e the completed 33-row added.tsv.gz was decompressed and kernel
checked separately. All used propext, Classical.choice and Quot.sound.
Source projection cost separate. 25b took 16.46s and f470 took 24.88s
including setup, compilation, joins, dual replay and export, excluding
imports and Lean. Together 352/41.34 = 8.51 marginal positions/s. The
interrupted batch lacks a reliable total. Per-opening ownership, zero
gains and exclusive counts are in inverse8-audit8.json. Prefix zero
had no incremental hit for the second body.

Reconstruction from prior inventories and new rows replayed 91,699
solutions in both models in about four seconds and checked the exact
partition into covered and 461 unresolved rows. This partition check
is native. Append extra state-hex and solution-hex TSV paths to the
last command for further integration, using a fresh output directory.
Only bodies with zero gaps emit BodyN.lean for separate kernel checking.
