# Full-family certificates for wave 195

The bundle contains 24 canonical bodies and 276,480 fixed-body corner rows.
All paired Lean sources passed kernel checks. Reconstruction required 269
supplemental words across rows 126 and 220. Short-entrance reuse supplied 93
and bounded direct search supplied 176. The `supplemental/` panel preserves
the full states, source provenance and search results. Its internal round 196
is a cutoff for source selection, not a separate indexed wave.

The manifest records the ledger and Lean hashes. The full-family certificates
cover the listed bodies and their allowed symmetry classes. They do not prove
the global bound. Check the bundle from `lean/` after building the project.

```sh
lake env python3 -B ../upper/construct23/family_proofs.py --check \
  --out ../upper/construct23/body_pilot/near-wave195/bundle
```
