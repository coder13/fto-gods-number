# Row 307 indexed gap receipts

All 115 original indexed gaps were reconstructed from the pinned
`global-return-gaps.tsv` row and the native corner ordering. Every word
passed both physical and native replay, including inverse replay. Of these,
114 match the frozen 11,424-word join bank and one matches the earlier
`round102_hits.tsv` archive. The Lean files certify all 115 full-state
upper witnesses individually. Their kernel checks ran sequentially.

The original indexed gaps are a subset of the 11,520 corner arrangements
on this fixed labelled body. Closing them does not certify the other
corners. The separate `body307-11424/audit.json` records the native
all-corner-bank check, one additional named receipt and 95 remaining corners.
The 64 geometric checks in that bank audit are a sample. The 115 indexed
receipts here each have a full geometric replay and a Lean proof.

From the repository root run
```sh
python3 upper/construct23/audit_index307.py
python3 upper/construct23/emit_index307.py
```
The second command regenerates and checks the Lean files with one thread
using the existing Lean 4.37.1 toolchain. The audit JSON records input hashes.
