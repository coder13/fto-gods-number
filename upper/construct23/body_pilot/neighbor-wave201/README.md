# Eight full bodies from pooled two-turn offers

The stage-244 incremental screen retained 49 candidate body orbits. Eight
had complete 11,520-corner unions using the recorded offers. All eight ledgers
passed independent native and physical replay and regenerated Lean kernel
checks. No new direct solves were needed.

Seven bodies have no match in the named complete, seam or indexed body
inventories checked. `poolT0` matches frozen indexed row 42. None matches a
previously bundled full body. Historical partial coverage remains unreconciled.
These certificates do not establish the global bound.

`screen.json` and `known.json` record the screen. `materialized/` contains the
ledgers and compressed per-corner origins. `bundle/` contains the checked
certificates. Inventory audits record the comparison scope.

Check the bundle from `lean/` after building the project with

```sh
lake env python3 -B ../upper/construct23/external_family.py --check \
  ../upper/construct23/body_pilot/neighbor-wave201/bundle
```
