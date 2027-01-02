# Cross-side unions in a common corner frame

The [experiment](family_wave_mixed_cross_union.cpp) retains all aligned
cross-side matches and every symmetry taking their bodies to the same
canonical key. It transports each corner index back to the corresponding
raw frame before testing either checkerboard side. Coverage uses the
existing ledger and metric policy from [the cross test](family_wave_cross.cpp).
The frame maps are checked to be bijections of the 11,520 corner rows.

On the 1,448-source archive, 131,607 matches gave 544,446 aligned
frames and 13,028 canonical bodies. Excluding the 1,448 sources left
11,580 bodies. Testing all corner rows with early exit found two
complete bodies, exactly the two previously found by the single-pair
cross test. This union supplied no additional complete body.

A separate 64-corner probe per body compared the first pair with the
union of all matches. Both covered 96,089 of 741,120 probes.
No body improved on this panel. The probe is a diagnostic, not an
exhaustive proof of equal partial masks. The full union run took
8.65 s and the probe run 38.09 s on the Mac, including setup and
loading. The original early-exit cross test is cheaper for these data.

[Full run](results/family-wave/mixed-cross-union/cross-union.log) ·
[Probe run](results/family-wave/mixed-cross-union/cross-sample.log) ·
[Complete keys](results/family-wave/mixed-cross-union/cross-union-closed.tsv)

This tests the existing two-side ledger policy. It does not rule out
cross-side coverage from additional independently generated entries.
No GPU rental or global proof credit resulted.
