# Pooled two-turn transfer to three new bodies

The stage-221 screen took 93.188 s and retained 63 candidate body orbits.
Candidates 0, 1 and 2 were absent from the named completed and frozen indexed
body inventories. Each had six or seven gaps after pooled offers. A second
short-entrance pass against 241 certified source bodies supplied 16 of the
19 gaps. Three bounded direct solves supplied the rest.

All three full ledgers passed native and physical replay and regenerated Lean
kernel checks. The inventory audits found no matching named body orbit.
Historical partial coverage is still unreconciled, so these are additional
certificates relative to the named inventories, with no global novelty claim.

`screen.json` and `known.json` preserve the source screen and the subtraction
of known indexed and repair receipts. `materialized/` contains the selected
partial ledgers and compressed origin maps. `supplemental/` records the last
19 states and the reuse and direct results. `bundle/` contains the complete
ledgers, Lean sources and hashes.

Check the bundle from `lean/` after building the project with

```sh
lake env python3 -B ../upper/construct23/external_family.py --check \
  ../upper/construct23/body_pilot/neighbor-wave200/bundle
```
