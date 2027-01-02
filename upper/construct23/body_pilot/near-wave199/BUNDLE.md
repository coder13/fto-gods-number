# Full-family certificates from wave 197

Twenty bodies from wave 197 have complete kernel-checked ledgers, covering
230,400 fixed-body corner rows. Nineteen reconstructed directly from the
archive. Row 190 needed six supplemental words, one from short-entrance reuse
and five from bounded direct search. The repair screen and row-190 results
are preserved under `near-wave197/`.

The four remaining wave-197 bodies, rows 585, 409, 571 and 374, had 3,770
archive holes after the one reused word. They are not credited as full bodies.
The manifest records ledger and Lean hashes. Verify from `lean/` after building
the project with

```sh
lake env python3 -B ../upper/construct23/family_proofs.py --check \
  --out ../upper/construct23/body_pilot/near-wave199/bundle
```
