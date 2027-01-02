# Shared middle segments on the frozen fixed-edge projection

From lower/h200 with the external directed-validation directory D:

    c++ -O3 -std=c++17 global_checker_refill_scan.cpp -o /tmp/scan
    python3 -B global_checker_middle.py "$D" base.tsv /tmp/scan
    python3 -B global_checker_middle.py "$D" more.tsv /tmp/scan --expand
    python3 -B global_checker_reverse3_proof.py more.tsv Middle.lean
    lean -j1 Middle.lean

From 6722 fixed-region witnesses take the first and final eight turns.
They give 5531 distinct first segments sharing 809 projected endpoints
and 24 final segments with 18 projected starts. A projection keeps the
edges and inactive centres. Index reverse actions of lengths 0..4 from
each final projection, join after three turns from each first projection,
and enforce normal transitions at the internal seam. This is a restricted
3..7 turn middle search. Archived spellings need not have a normal middle.
Expansion supplements final segments using a 4 plus 0..4 reverse join
from the common frame, retaining 35 in total. All three segments cost
at most 8+7+8. All selected combinations are evaluated, including those
outside the heuristic interruption thresholds.

For each suffix and middle, undo both from the goal to recover a full
cut state y. Equal y allows retaining just one cheapest suffix for all
compatible first segments because any such head h gives the same start
by reversing h from y. No seam constraints are imposed between segments.
The expanded count drops from 6764018 to 4838904 combinations. Native
products field lists rejected/kept by heuristic, corresponding hole hits
with multiplicity, and inner-loop seconds. Every reported hit receives
a full dual-model replay and an independent dense mask check.

Expanded 219 distinct mask misses, zero overlaps with local union.tsv,
eight.tsv or both8/both.tsv, 11 overlaps with b-{bank,draw,free,paired,
repair,reverse}/verified.tsv. 208 remaining in 208 bodies, including all
170 in base. Do not add the two counts. Lean 4.37.1 verified both sets
separately with propext, Classical.choice and Quot.sound. Only concrete
positions certified. Timings about 4.41 and 5.61 seconds respectively
including setup, replay and local dedup, excluding compilation, imports,
earlier bank generation and Lean. No global novelty or body closure claim.
