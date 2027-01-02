# Full-family certificates for wave 194

The bundle contains 24 distinct canonical bodies and 276,480 fixed-body
corner rows. All paired Lean sources passed kernel checks. The 10 supplemental
words in `repair_words.tsv` were replayed in the native and physical models.
The manifest records hashes for each ledger and Lean source. Coverage applies
to the listed bodies and their allowed symmetry classes.

To check the bundle from `lean/` after building the project, run

```sh
lake env python3 -B ../upper/construct23/family_proofs.py --check \
  --out ../upper/construct23/body_pilot/near-wave194/bundle
```
