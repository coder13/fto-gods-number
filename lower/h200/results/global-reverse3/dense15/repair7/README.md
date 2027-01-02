# Family 7 and first-pass residual sharing

From lower/h200, with a fresh scratch directory for the output

    d=results/global-reverse3/dense15
    q=$d/repair7
    python3 -B global_checker_repair_audit.py /tmp/repair7-audit $q/r1 $q/r2 $q/r3 $q/r4
    cmp /tmp/repair7-audit/added.tsv $q/added.tsv
    python3 -B global_checker_panel_family.py /tmp/repair7-proof $d/added.tsv.gz $d/body3/direct3.tsv $q/added.tsv
    cmp /tmp/repair7-proof/body7.txt.gz $q/body7.txt.gz
    python3 -B global_checker_reverse3_proof.py $q/added.tsv /tmp/Repair7.lean
    python3 -B global_checker_reuse140.py
    cd ../../lean
    lake env lean -j1 /tmp/Repair7.lean
    lake env lean -j1 /tmp/repair7-proof/Body7.lean

Direct baseline with prebuilt tables, one CPU worker, prior 217 distinct
targets. Repair script global_checker_nearest_repair.py accepts input,
output stem and nominal milliseconds. R1 used remaining217.tsv, R2 used
the remaining body 7 only. R3 and R4 each used the preceding .left file.
Logs include worker startup and replay. Limits are not exclusion tests.

| Pass | ms | Attempts | Solved | Seconds |
|---|---:|---:|---:|---:|
|1|150|217|63|29.047|
|2|2000|14|7|22.611|
|3|6000|7|6|27.586|
|4|15000|1|1|8.208|

Body 7 had 22 residuals before R1, eight solved in R1. The complete
11,520-row theorem passed in 5.046 seconds with built imports. Body 3
was reconstructed byte-identically. No historical novelty assumed.

## Can suffix work be shared?

For each exact depth, enumerate only the existing allow grammar, using
all 140 remaining targets. Edges are unique and initially identical,
so unequal edge permutations cannot meet. Within each edge bucket,
group by the full 24 centre colours. A single prefix and body cannot
merge distinct corners because its corner action is invertible. Expand
all ties exactly. Full brute replay agrees for depths 0 through 2.

Depth four has 4,865,280 requests and 4,864,899 distinct full states.
Exact-key caching can save at most 381 calls (0.00784%) at this depth
under uniform unit costs, even ignoring prior-move restrictions. No
wall-time bound if costs vary. No symmetry quotient or cross-depth
credit. There are only 207,700 distinct bodies, allowing up to 23.42x
fewer body-only calls. This cannot be applied to corner-dependent work.
A useful control would compare full elapsed time and identical positive
replay for shared body-index probes plus live corner masks vs independent
queries. Reject if index construction and mask transport erase the gain.
