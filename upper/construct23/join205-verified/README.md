# Join 205 reconciliation

The pinned input SHA-256 is
`0911b0b0b159b98ba43078d5471888efa9a075c781762890c6daede168c68973`.
All 205 words passed native, geometric and inverse replay. Against the
125-entry prior union, the named dated round and wave hits, and the two
row-307 bank files, 71 remain distinct. These 71 passed sequential Lean
kernel checks. Their lengths are 21:1, 22:11, 23:59, across 46 rows.

The explicit and fixed-bank flags may overlap each other and the prior
union. The bank audit checks only matching bank words, including symmetry
transports. Other historical partial inventories may contain overlaps.
This is an indexed receipt result. It does not complete row 307 or the
global 23-turn proof.

Reproduce from the repository root with `python3 upper/construct23/batch_receipts.py upper/construct23/join205-verified/join205.json --sha256 0911b0b0b159b98ba43078d5471888efa9a075c781762890c6daede168c68973 --baseline upper/construct23/lift125-audit/join125.json --fixed-bank 307=upper/construct23/body307-11424/total-11424.tsv --fixed-bank 307=upper/construct23/body307-delta/delta.tsv --out /private/tmp/fto-join205-recheck --lean --check-lean`. Named round inventories can grow, so compare the recorded hashes in `audit.json` before comparing counts.
