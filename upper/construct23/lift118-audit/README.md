# Lift118 witness audit

The frozen union contains 118 distinct full-state symmetry classes.
All words were independently checked in the native and geometric models.
The length and inventory overlap details are in `audit.json`.

The Lean files certify the 16 classes beyond the earlier lift102
snapshot. They include any overlap with other named inventories. The
comparison records those overlaps separately. Historical partial inventories
outside the named inputs remain unaccounted for.

Run `python3 upper/construct23/audit_lift118.py` from the repository root.
Run `python3 upper/construct23/emit_lift118.py` to regenerate the Lean
sources and `python3 upper/construct23/check_lift118.py` to kernel-check
them sequentially with one thread. The existing Lean 4.37.1 toolchain is
used. The audit uses the local inventory paths recorded in its JSON output.
No unrestricted distance exclusion or global diameter proof is implied.
