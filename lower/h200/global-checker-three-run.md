# Three checkerboard runs

For a fixed anchor and seams U,V, the route is A U B V A. The membership
procedure in `global_checker_three_run_membership.py` recovers the three
trits from the edge equation, the middle core from the second center
palette, and the last core from the corner action for each first core.
It checks the first palette and charges all three shortest checkerboard
actions, both seams, and the anchor. It returns the least additive price
in this route class. The full state is replayed before returning a witness.

The shallow independent enumeration agrees on 24 positive and 12 random
controls. Eight larger witnesses were checked in both physical models.
The procedure covers arbitrary input states for fixed seams, with its
runtime depending on edge and palette collisions. It has not proved that
every target has such a route.

For slice 1, anchor `a6` and seams `30,03`, fixing the trits to
`7,66,27` gives 11,706 distinct states at total cost at most 21.
The middle core is distinguished by the second palette. For each middle
core, the code takes the cheapest outcome for each corner action among
171 affordable outer-core pairs. All outcomes are replayed in the native
model, with eight dual-model controls. The union has zero overlap with
the three named five-middle families and the frozen witness bank checked
by this script. Other historical inventories remain unreconciled.

`global_checker_three_run_capacity.py` counts all affordable factor
tuples satisfying the first palette, with both seams fixed. It allows
all trits and cores and ignores other coordinates and collisions, so it
is an upper bound on distinct states. For slice 1 at budget 23 the
upper bound is 1,830,071,508 states. The bound is specific to those
seams and the survey anchor for each slice. Across the 24 survey slices
the largest fraction at budget 23 is 0.000002293%. These seams alone
cannot cover a slice.

Reproduce from `lower/h200` with the existing Python environment.

```sh
python3 -B global_checker_three_run_membership.py
python3 -B global_checker_three_run_fiber.py
python3 -B global_checker_three_run_union.py
python3 -B global_checker_three_run_capacity.py
```

Save the fiber output as `results/global-checker-three-run-fiber.json`
before running the union script. Recorded results are in the matching
files under `results`. These are computational checks in the native
model. Global coverage and the numerical census have no new Lean proof.
