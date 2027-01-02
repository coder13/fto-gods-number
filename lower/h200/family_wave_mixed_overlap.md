# Overlap with conditional-centre search

**Superseded.** The original adapter omitted B-centre partitioning.
See [the corrected overlap comparison](family_wave_mixed_monotone.md).

**Superseded for source-aligned comparisons.** The original mixed
generator inverted the source token moves. Its own solutions were
replayed successfully, but its inputs differed from the intended panel.
Use the corrected [aligned experiment](family_wave_mixed_aligned.md).

The [adapter](family_wave_mixed_overlap.cpp) runs the original
[conditional pipeline](family_wave_strip_scan.cpp) on the same four
held-out lists, restricted to the 1,024 tokens per list used by the
[mixed experiment](family_wave_mixed_scale.md). It retains the original
eight continuations and uses the original compiled rule book.

For each completed block it reconstructs a representative from the
source token and continuation. Both methods canonicalize under the full
933,120-element B action before comparing keys. Each matched block is
counted once. The [overlap rows](results/family-wave/mixed1024/overlap.tsv)
identify the zero-based mixed receipt row, input-list index and lane.

| Measure | Blocks |
|---|---:|
| Mixed additions beyond zero-edge baseline | 30,001 |
| Already completed by matched conditional pipeline | 228 |
| Remaining after that overlap deduction | 29,773 |

The [run](results/family-wave/mixed1024/overlap.log) took 8.73 seconds
on the Mac, including setup, rule loading and comparison. Compilation
and input extraction are excluded. The [subset extractor](family_wave_mixed_subset.py)
selects the exact source tokens. The older pipeline on the full lists
and other historical searches can cover additional blocks. The 29,773
therefore measure incremental coverage only against this matched subset.

The [mixed audit](family_wave_mixed_audit.cpp) checks the 60-site
alignment and executes 33 complete solving scrambles per block in the
72-sticker model. The native subgroup census and formal transfer remain
separate proof obligations. No GPU runtime has been measured for this
extension.
