# Compressed four-run fiber

Fix the frame-1 anchor, A cores 694 and 4, and trits 43, 4, 4, 0 on slice 6.
The two B cores and all final corner actions remain free. Each run is charged
its shortest native labelled action price.

Write the B cores as e and f. For final corner action g, faithfulness of the
corner projection forces f = f0(e) g in the corner group. Since the B-core
projection to corners is injective, the same identity holds for full B cores.
The S1 output is therefore the base S1 output for e, acted on by B_g. Right
action is bijective. Consequently the distinct base palettes index disjoint
states for each g, and different g have distinct corners. The edge and S0
coordinates are constant. This is an exact state key for this fiber.

There are 193 unpriced base palettes and 11,520 corner actions. Pricing each
class over its possible e and forced f gives 2,223,360 distinct states within
21 and within 23. All are within 21 for the chosen fiber. Against the retained
depth-5 two-run catalogues and slice-6 unseamed fiber at the same anchor,
23,004 prior states intersect the fiber, leaving 2,200,356 marginal states.
Other anchors and historical partial inventories remain unaccounted for.

The compressed scan takes about 3 seconds after setup and includes 32
independent physical sample replays. The separate eight-corner pilot
physically replayed all 1,544 states and agreed with the compressed counts.
The full fiber's unpriced capacity is only 2,223,360 of the
1,019,744,590,233,600,000 states in the named slice. It cannot close the
slice. The all-short-anchor four-run bound is inconclusive because its upper
exceeds the slice size. Neither result proves a global distance bound.

Run `python3 global_checker_four_run_compressed.py` after generating the
slice-6 and eight-corner artifacts. The output includes a deterministic
representative digest and 32 replayable samples. The unpriced group identity
is mathematical, while the price and native state counts remain computational.
