# Orbit-filtered anchor capacity

The earlier anchor-radius calculation assumes every requested palette can be
reached from every anchor. The left core acts on the selected twelve centers.
Partition the 369,600 balanced labelled palettes into its 66 orbits. For a
middle word and right trit, reverse their actions on the named target. A left
core can match only if this required palette and the anchor palette lie in
the same orbit. When they do, the number of compatible cores equals the
anchor's stabilizer size. The bound multiplies by that size and an optimistic
maximum of the compatible left price histograms, then charges both ends,
the anchor and the middle. It counts collisions repeatedly.

For all full-state anchors through four moves from any goal, and all
normalized middles through five moves, the resulting upper bounds are as
follows. Ranges span the 24 named slices.

| Anchor radius | Budget 23 | Budget 21 |
| ---: | ---: | ---: |
| 3 | 1.7862–2.7752% | 0.4219–0.6662% |
| 4 | 12.3731–17.2790% | 2.1602–3.0719% |

No slice can be covered by that route class at budget 23. Longer middles,
more distant anchors, other end orders and general mixed solutions remain
open. The percentages are upper bounds, not observed coverage.

The program checks the anchor stabilizer histogram against the independent
radius census and the middle word counts against the Global search's census.
The projection and product assumptions are those of the native checkerboard
factorization. No Lean proof of this bound is included.

From `lower/h200`, first generate the radius census if needed, then run

```sh
python3 -B center-fibers-audit/anchor_radius_capacity.py > /tmp/anchor-radius.json
python3 -B center-fibers-audit/anchor_orbit_capacity.py > /tmp/anchor-orbit.json
```

Compare the second output with `center-fibers-audit/anchor-orbit-capacity.json`
after ignoring elapsed seconds. A C++17 compiler is required.

## Six-turn middle

The same enumeration through six middle turns takes about 65 CPU seconds on
this machine. At budget 23, the upper bounds for radius-four anchors range
from 80.6870% to 102.8813%. Twenty-three of the 24 slices remain below 100%.
Slice 6 is inconclusive at 102.8813%. At budget 21 all slices are bounded
between 10.9932% and 14.1984%.

The five-turn prefix of the new output matches the separately regenerated
five-turn run. To reproduce the extended result, run

```sh
python3 -B center-fibers-audit/anchor_orbit_capacity.py --middle 6 > /tmp/anchor-orbit-6.json
```

Compare with `center-fibers-audit/anchor-orbit-capacity-middle6.json` after
ignoring elapsed seconds.
