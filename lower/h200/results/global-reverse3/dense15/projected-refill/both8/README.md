# Chained projected replacements

One fixed edge and inactive palette. From lower/h200 with D the external
directed-validation directory, W a fresh scratch directory:

    c++ -O3 -std=c++17 global_checker_refill_scan.cpp -o "$W/scan"
    python3 -B global_checker_projected_refill.py "$D" "$W/rev.tsv" 8 --join --sparse --solved-end --save-end "$W/mid.tsv"
    python3 -B global_checker_projected_refill.py "$D" "$W/both.tsv" 8 --join --sparse --native "$W/scan" --from-end "$W/mid.tsv"
    python3 -B global_checker_double_audit.py "$D" "$W"
    python3 -B global_checker_reverse3_proof.py "$W/delta.tsv" "$W/Double.lean"
    lean -j1 "$W/Double.lean"

Start with 6722 original forward witnesses. Replace the final eight turns
by at most eight reaching the same goal frame while preserving projected
cut coordinates. This supplied zero dense misses. Retain one shortest
observed solution per distinct nonseed start (14329). Then replace up to
eight initial turns with the native mixed depth-eight rule, checking both
screen branches. The two cuts do not overlap. Every new solution is checked
as a whole. The handoff keeps only the 259 used intermediate rows in
sources.tsv. Copy that file to W/mid.tsv alongside both.tsv for a standalone
audit without regeneration. The external mask and overlap inputs still apply.

Of 345 hits outside the dense mask, 91 overlap union.tsv or eight.tsv,
18 overlap six external b-* lists, three overlap both. The 239 remaining
rows use 178 intermediates from 168 original starts. 210 replace 8 by 8
at the initial end, 20 replace 7 by 8, 9 replace 8 by 7. No entire body
closed by this batch. Raw scoped differences only, no symmetry novelty.
The first phase took 0.95s before intermediate export and the second 5.20s
including reading and replaying intermediates, excluding compilation,
imports, and prebuilt data. Independent kernel verification of 239 concrete
lanes took 1.06s on Lean 4.37.1 with propext, Classical.choice, Quot.sound.
Native provenance and overlap checks are outside the kernel.
