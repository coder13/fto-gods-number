# Filtering same-scramble mixed pairs

For two suffixes P and Q applied to the same source, an aligned
B action h must satisfy P h = Q on edges. The source edge labels are
distinct, so they cancel. The edge part of P⁻¹Q must belong to the
81-element B edge subgroup. The [filtered generator](family_wave_mixed_local_filtered.cpp)
checks this condition before constructing entries. It also verifies
that the B core fixes edges and the trits give all 81 actions.
Zero-edge pairs are excluded because this experiment targets mixed pairs.

With the fixed greedy32 selector, 24 of 496 variant pairs pass the
filter, involving 24 variants. The two fresh panels produced
30,242 and 30,325 unique same-source mixed keys, identical to the
[unfiltered local generator](family_wave_mixed_local.cpp). Generation
and the [corner audit](family_wave_mixed_audit_corner.cpp) took
5.51 and 5.23 s, versus 7.82 and 7.53 s unfiltered. These timings
include setup and exclude extraction and compilation. An all-128
control on 128 tokens per list also matched 3,704 keys.

The filter does not cover pairs from different source tokens or
short-entry and zero-edge coverage. The filtered keys retained
30,210 / 30,294 of the full generator's 30,236 / 30,317 mixed keys.
It is a first-pass optimization with a residual obligation.

The [logs and compressed receipts](results/family-wave/mixed-local-filtered)
contain the native and sticker entry checks. The
[transported-tip bridge check](family_wave_mixed_corner_bridge.py)
checks the actual B route and its Lean convention. The
[full B-action comparison](family_wave_mixed_corner_group.cpp)
found 932,958 nonexceptional actions, all accepted by the original
10/10 test. The original test accepted 17 additional exceptional
actions. No GPU rental or global coverage credit resulted.
