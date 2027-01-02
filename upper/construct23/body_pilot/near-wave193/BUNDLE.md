# Full-family certificates for waves 192 and 193

The `bundle/` directory contains 36 distinct canonical bodies and 414,720
fixed-body corner rows. Each compressed ledger contains a solution of at
most 23 turns for every one of the 11,520 legal corner rows. The paired
Lean sources use `GlobalRadius.cover` for the corresponding symmetry class.
All 36 sources were kernel-checked. The manifest records source and ledger
hashes. This does not establish the global 23-turn bound.

Reconstruction used the archived family trace, the indexed receipts and
44 supplemental words in `repair_words.tsv`. The supplemental words were
replayed in both native and physical models. Row 76 required 42 repairs and
row 432 required two. The source archive and reconstruction procedure are
documented in `upper/construct23/README.md`.

To regenerate and check the Lean sources from the ledgers, run from `lean/`
after building the Lean project.

```sh
lake env python3 -B ../upper/construct23/family_proofs.py --check \
  --out ../upper/construct23/body_pilot/near-wave193/bundle
```
