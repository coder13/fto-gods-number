# Edge checkpoint delay

Let e be the projected edge distance to any goal frame. Let t be the first
edge-solved time on a route solving the whole puzzle within 23. In the
absence of a successful route take the minimum such t as infinity.

For a checkpoint ceiling C(s) and an edge threshold k, at least

    sum(edge_mass[0..k]) × 11520 × 369600² / 576 − C(s)

full symmetry classes have e ≤ k and every successful route satisfies
t ≥ s+1. Thus they require t−e ≥ s+1−k. This uses the legal product
factorization and maximum orbit size, without a free-action assumption.
The input edge histogram is the weighted all-goal projection from
results/family-wave/edge-distance-projection.json. The caps come from
Pi round 170 target174/trace.json early[s] plus the different-frame
allowance 230423395290818609924 for 11 ≤ s ≤ 16.

At k=9 the resulting minimum fractions of all classes are 51.4358%
for delay six, 39.6880% for seven and 21.4164% for eight. This limits
edge-first strategies even with adaptive edge routes. These sets may
overlap. None is a proof of a distance-24 example.

The shifted projection in target174 is sound under the stated native
inputs. For a nonidentity frame g, every shifted Gram entry with
lengths summing to less than 12 vanishes. Both projection corrections
and their mutual term satisfy that inequality. Translation is an
isometry on the full edge permutation space. The 11 frame choices
must be summed after suffix normalization because the symmetry may
change g. The script checks the 12 inverse-rank table entries and the
move, frame and edge actions for all 576 symmetries. It does not
rebuild the distance table or the native Gram counts. The Lean file
EdgeDetour.lean checks the conditional arithmetic and time implication.
