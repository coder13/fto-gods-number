# Three pooled bodies and a three-turn pilot

The stage-258 two-turn screen and short-entrance reuse reduced the selected
three bodies to 35 residual words. Bounded direct search supplied all 35.
The resulting full ledgers passed native and physical replay and regenerated
Lean kernel checks. They match frozen indexed rows 207, 555 and 193.

The separate three-turn pilot tested 25,088 entrances from eight hash-selected
parents in 122.963 s. It found three candidate bodies, one absent from the
two-turn screen, and no complete union. Combining offers reduced one
candidate's screened gap from 39 to 17. The pilot did not improve the best
residuals after existing receipts and short-entrance reuse. It receives no
full-family proof credit. Its plan and screens are in `three-entry-pilot/`.

The two-turn screen, selected partial ledgers, origins and supplemental solves
are preserved here. Check `bundle/` from `lean/` after building the project with

```sh
lake env python3 -B ../upper/construct23/external_family.py --check \
  ../upper/construct23/body_pilot/neighbor-wave203/bundle
```
