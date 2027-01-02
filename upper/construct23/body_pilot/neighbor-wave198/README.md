# Pooled two-turn certificates

The stage-215 screen examined 48,160 parent/entrance pairs and found 69
candidate body orbits under the 64-missing cutoff. It took 583.47 s locally,
including source loading. The best screened union left four corners missing.
Matching those missing corners against the existing indexed and repair
receipts closed five candidates without new search. A sixth candidate needed
four bounded direct solves. All six full ledgers passed native and physical
replay and regenerated Lean kernel checks.

The six bodies match frozen indexed rows 99, 371, 404, 479, 612 and 624.
These are full-family certificates for those bodies, not six globally novel
body orbits. Other historical partial coverage is unreconciled.

`screen.json` records the frozen source hashes and offered routes.
`materialized/` contains the selected partial ledgers and compressed origin
maps. `last4/` records the direct solutions for candidate 0. The complete
ledgers and generated Lean sources are in `bundle/`. The remaining candidates
are unknown beyond the specific offers and receipts examined.

From `lean/` after building the project, check the bundle with

```sh
lake env python3 -B ../upper/construct23/external_family.py --check \
  ../upper/construct23/body_pilot/neighbor-wave198/bundle
```

The screen can be repeated from the repository root using a fresh output
directory and `pooled_two_entry.py --stage 215 --limit 64` with
`--previous upper/construct23/body_pilot/two-entry-pool130/limit64.json`.
`materialize_two_entry.py` combines the recorded offers with indexed and
repair receipts. Later receipts can change its output.
