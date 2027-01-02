# Joint corner and centre-palette distance gate

This projection retains all corners and one full balanced centre palette.
The 288 symmetries preserving that palette conjugate the 16 moves and
preserve the 12 solved frames. The implementation canonicalizes the corner
first, then minimizes the palette over every corner-minimizing symmetry.
The other palette is covered by a side-swapping symmetry.

The native quotient BFS checked every reached edge and descending neighbour.
Its orbit-weighted mass is all 4,257,792,000 corner/palette pairs, with
projected diameter 11. An independent explicit Python BFS checks the first
four layers. The distance table is computational evidence. The Lean
`ProjectionDistance` theorem proves admissibility assuming the edge and
goal conditions, which have not been proved for this table in Lean.

`bench50k.json` records a matched bounded DFS from 50,000 seeded
15-turn starts. The baseline uses the existing two-edge/palette and
corner/edge/colour gates over 16 symmetries. Adding the joint gate for both
palettes changed depth-17 nodes from 3,226,000 to 122,410 and depth-18
nodes from 1,216 to 486. The median of three native runs was 4.751 s
without and 1.707 s with the gate. This excludes table construction and
compilation. It measures this harness, not the production solver or GPU.
The native lookup was checked against 500 Python lookups.

`masks.json` applies the necessary condition
`max(h_A, h_B) ≤ k` to all 11,520 corners of each of 8,192 frozen
independent bodies. At k=8, 28,078,673 of 94,371,840 positions survive.
No body is empty. Surviving positions are not solved. The edge coordinate
is ignored, and the two palette distances are independently minimized.
The mask is useful only where the remaining move budget is at most 11.

Reproduce from the repository root on a little-endian machine with C++17.

```sh
python3 -B lower/h200/global_checker_corner_palette.py --samples 100 --bundle NEW_BUNDLE
python3 -B lower/h200/global_checker_corner_palette.py --samples 0 --bench-starts 50000
python3 -B lower/h200/global_checker_palette_masks.py NEW_BUNDLE --budget 8 --masks NEW_MASK_FILE
(cd lean && lake env lean Fto/Lower/ProjectionDistance.lean)
```

The bundle manifest hashes the distance and transport tables. The optional
mask file is body-major, 1,440 bytes per body, least-significant bit first
in the sorted corner order of the frozen region. The first two full-body
histograms are independently reconstructed in Python.

This is a pruning improvement. It does not establish new full-state
coverage or a distance-24 position.
