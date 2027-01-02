# Bounded inverse-ball experiment

For a concrete 13-turn scramble W and an A-only continuation g of
distance at most ten, the state solved × inverse(g) × inverse(W)
has a solution of at most 23 turns. The [native pilot](family_wave_inverse_ball.cpp)
enumerates four balls and compares their full-site symmetry keys with
the frozen packed inventory. It generated 3,732,352 states in 9.69 s
including index setup. One overlapped the frozen inventory. The
remaining 3,732,351 were distinct within the tested full-symmetry
union. Other historical inventories were not subtracted.

The [factorized intersection](family_wave_inverse_ball_algebra.py)
counts raw oriented ball intersections using the disjoint corner and
edge factors and joins their centre signatures. It removes the 32
out-of-radius actions on each side without enumerating the whole ball.
The four selected balls have pairwise zero raw intersections. This
does not establish that all their symmetry images are disjoint.

[Controls](results/family-wave/inverse-ball-v1/controls.json) compare
against direct enumeration, including a 933,056-position intersection
for a generator shift and a one-position A/B intersection. Factorized
queries took about 0.05 s each versus 0.5–0.6 s for the direct Python
controls. A scalable symmetry-union algorithm and historical overlap
accounting remain open. No global proof credit follows.

Run `python3 -B family_wave_inverse_ball_controls.py` for the controls.
The [pilot evidence](results/family-wave/inverse-ball-v1/) records the
selected scrambles, native output, and 400 dual-model sample replays.

The native pilot inputs are regenerated with
`family_wave_inverse_ball_inputs.py` from the frozen mixed-aligned
receipts, paired inventory, prefix-4 inventory and multi inventory.
Compile `family_wave_inverse_ball.cpp` with C++17 and pass the generated
directory as its argument. The audit script checks sampled witnesses in
both models. The hit script separately replays the single old-inventory
intersection.
