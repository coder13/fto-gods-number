# Reusing projected prefixes on 6,722 frozen forward seeds

From lower/h200, D points to external directed-validation. Use

    python3 -B global_checker_projected_refill.py "$D" five.tsv 5
    python3 -B global_checker_projected_refill.py "$D" six.tsv 6
    python3 -B global_checker_projected_refill.py "$D" end6.tsv 6 --solved-end
    cut -f1,2 six.tsv > hits.tsv
    python3 -B global_checker_reverse3_proof.py hits.tsv Hits.lean
    lean -j1 Hits.lean

Keep the suffix if a replacement prefix lands on the same edges and inactive
colours. Apply the inverse replacement to the old cut state to get the new
start. Every seed shares the initial projection. For the solved-end control
keep the solving prefix and replace the last six turns, requiring the same
projected cut from the common goal frame. No restriction by empirical
interruption thresholds. Only signed same-face and opposite ordering rules
in enumerating replacements. No claim of exhaustive distances.

Five: old and replacement lengths through five, zero additions. Six:
at least one length six and at least one A turn in either segment.
287025 distinct nonseed positions, 11 outside the frozen union, ten
6-to-6 and one 4-to-6. One length 22 and ten length 23. Each in a distinct
body with 15 to 36 prior gaps, so no closures. None of these raw states
in b-{bank,draw,free,paired,repair,reverse}/verified.tsv at time of audit.
Solved-end control: 17 distinct projected cuts vs 1036 in the first-end
index, 13657 distinct nonseed positions, zero additions. Timings in JSON
exclude imports and pre-existing receipts. Eight-g union.bin SHA256
1eec731fc5759d63921b589bfad312aac3c8d34a36b05eda9ff2cf50839518ed.

six.tsv columns are state, solving sequence, source state, cut, replacement
length. Both physical models passed. Lean 4.37.1 covered all eleven concrete
states with propext, Classical.choice and Quot.sound. Overlap is native
and scoped to the named files, no global novelty claim.

## Exact short joins

Append --join to the six command above, or run depth 7. For solved-end
use both --solved-end and --join with 6 through 10. The final two TSV
fields in this direction are the retained prefix length and replacement
length. The input seeds all have the same goal frame. Index short paths
from the common projection, retaining every spelling. For longer paths
look up the cut projection pulled back by the inverse right segment,
checking the normal spelling rule at the seam. Both projected site sets
are invariant. A unique fixed split is used per length. The nodes field
counts left visits plus right lookup attempts, not full positions.

Six reproduced all eleven rows byte for byte. Seven reached 116 including
those eleven. Solved-end 6/7/8 yielded zero, 9 gave four, 10 six including
all four, disjoint from seven. Total 122 raw positions in 122 bodies,
with 9 to 45 prior holes apiece. Three also appear among the six external
b-*/verified.tsv files (overlap.txt), leaving 119 vs those and the dense
mask, including the original eleven. No historical or symmetry novelty
inferred. No body closed.

The union.tsv ledger passed dual replay and global_checker_reverse3_proof.py
with Lean 4.37.1 (propext, Classical.choice, Quot.sound). Independent
of the timing results. Seven used 0.58 s indexing and 32.15 s checking
candidates. Solved-end 10 used 24.66 s indexing and 0.17 s checking.
Different bottlenecks, both low yield. See per-run JSON for setup.

## Eight-turn screened additions

From lower/h200 with D pointing to directed-validation:

    p=results/global-reverse3/dense15/projected-refill
    python3 -B global_checker_projected_refill.py "$D" /tmp/seven.tsv 7 --join --screen --sparse
    cmp /tmp/seven.tsv "$p/seven.tsv"
    python3 -B global_checker_projected_refill.py "$D" "$p/eight.tsv" 8 --join --screen --sparse
    python3 -B global_checker_refill_delta.py "$D"
    python3 -B global_checker_reverse3_proof.py "$p/delta8.tsv" /tmp/Delta8.lean
    lean -j1 /tmp/Delta8.lean

Heuristic: keep a candidate only when both removing the first eight
turns and removing the last eight leave at least four A turns apiece.
At a cut i, for a replacement of length j at most eight, the former
count is determined by the seed starting at i+8-j. The latter is the
sum of the replacement weight and the seed weight from i to eight
before the end. Grouping cuts by j and required weight avoids constructing
every product. No coverage is inferred from rejection. Sparse lookup
binary-searches the sorted missing corners for a palette and confirms
hits against the dense mask. Both screened seven-turn trials reproduced
the 116 reference rows byte for byte, with 72883 vs 1637006 products.
Timings are single runs and dense file cache state is uncontrolled.

Eight turns took 8.85 seconds including the index and candidate checks
excluding imports and existing artifacts. 555 hits outside the mask,
116 in union.tsv and 21 among six external inventories, three shared
between those exclusions. 421 additions in 421 bodies after subtraction,
none completing a body by this batch alone. All 555 checked in both
models with source linkage. Lean 4.37.1 verified all 421 delta lanes in
0.965s using only propext, Classical.choice, Quot.sound. No symmetry
or broader prior reconciliation. No exhaustive eight-turn claim.

## Unscreened native control and goal frames

Compile with c++ -O3 -std=c++17 global_checker_refill_scan.cpp -o /tmp/refill
and run the projected script with depth 7 or 8 and --join --sparse --native /tmp/refill.
No --screen. The binary reads trusted local little-endian tables. It tests
every eligible mixed product at this depth, including heuristic rejects.
fast*.json native fields are rejected products, retained products, hits
among rejects, hits among retained, seconds inside product loops. The older
native*.json used Python permutation composition before serialization.
Both native passes produced identical receipts. Versus the original Python
screen, target sets matched exactly, with alternative valid solutions for
5 of 116 and 45 of 555 because the native pass keeps the last hit.
No additional gap among 1564123 and 6339821 rejected products respectively.
This is local evidence only. Eligibility still requires the exact projected
cut, at least one A move and maximum segment length equal to the depth.
No unrestricted distance rejection follows.

For the solved end run depth 8 or 9 with --join --sparse --solved-end
--all-frames. This joins all twelve possible goal frames against each
fixed cut. 21062/23677 products respectively, identical to single-frame
counts, with zero/four hits. The four are byte-identical to rev9.tsv.
Total incremental gain zero. Cost including setup was 1.40/13.17 seconds
excluding imports and the pre-existing banks. This result does not carry
over to other cuts or other seeds.
