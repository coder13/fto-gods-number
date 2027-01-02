# Edge entrance screen

The depth-six screen found no matching edge projections on the frozen
272-target panel across 576 actions. The native BFS visited 748,965 edge
states. This rules out the specified fixed-frame ordered construction
with an outer word of at most six turns for those transformed targets.
It does not exclude other 23-turn solutions.

`EntranceObstruction.lean` proves the projection implication for any
specified word bound. The screen's numerical enumeration and its
connection to the panel are native evidence. The Lean theorem does not
claim that the native run was complete.

The 7+3 join is implemented in `edge_entrance_deep.cpp` and has passed
a 2+2 control against all 13,297 edge projections through depth four.
The full depth-ten run awaits coordination of an authorized Bespin CPU
slot. It has not been launched. One shortest edge representative is used
per projection, so a failed full-state join can miss alternate paths.

Reproduction commands from the repository root

```sh
c++ -O2 -std=c++17 -DFRONT_DEPTH=2 -DBACK_DEPTH=2 upper/construct23/edge_entrance_deep.cpp -o /tmp/edge-control
python3 -B upper/construct23/edge_entrance_control.py --native /tmp/edge-control --output /tmp/edge-control.json
cd lean
lake env lean -j1 ../upper/construct23/EntranceObstruction.lean
```

The full executable uses the default 7+3 limits. Run it with
`edge_entrance_screen.py --depth 10` and the pinned coordinator
`Concrete.lean` input after coordinating a CPU slot.
