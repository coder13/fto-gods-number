# Row 307 bank delta

The coordinator's frozen 11,439-word bank extends the 11,424-word snapshot
without changing or deleting an earlier word. The 15 added entries are
stored here as a delta. One (corner 1293) was already in the indexed-gap
certificate. The other 14 have separate kernel-checked receipts. All
15 pass native, geometric, and inverse replay.

The previous bank's audit and the delta together cover 11,439 of the
11,520 enumerated fixed-frame corners. The remaining 81 have no receipt
in this bank. This is not a complete fixed-body theorem or a global
novelty count. Other inventories may have overlapping words.

From the repository root run `python3 upper/construct23/audit_bank_delta307.py`.
To regenerate and check the 14 new Lean receipts run
`python3 upper/construct23/emit_bank_delta307.py` with the local Lean
4.37.1 toolchain available at the path in that script. The manifest
pins the prior and delta hashes and the reconstructed full-bank hash.
