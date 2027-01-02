# Pooled constructive families, snapshot 70

The union in PooledFamilies70.lean covers 70 distinct fixed bodies, each with 11,520 corner rows. The checked inventory reports 736,018 full-state symmetry orbits and 423,567,360 raw framed states after stabilizer accounting. These counts describe the union of these bodies, not net new coverage against every other method.

The frozen two-entry screen in two-entry-pool56/screen.json supplied 14 candidates. All 14 received complete family certificates in waves 101–116, with round numbers reserved for the imported receipt batches. The prefill step first transports indexed and panel words and then queries complete-family entrances. Remaining targets receive bounded direct search. Each completed family was replayed in the native and geometric models and checked in Lean.

The union theorem states that every legal state in the certified union is within 23 turns. Its upper_if_cover theorem retains the separate universal covering hypothesis. That hypothesis remains open.

Rebuild the union source and inventory from the repository root with:

```sh
python3 -B upper/construct23/body_pilot/pooled_union_proof.py /private/tmp/fto-union --stage 70
python3 -B upper/construct23/body_pilot/pooled_family_inventory.py 70
```

To independently compile all archived family modules and the union, run the first command with a fresh work directory and --compile in the repository Lean environment with lake and lean on PATH. The audit JSON records the checked source hash and axioms. Inventory hashes authenticate archived sources and ledgers. The inventory's comparisons include the pinned completed-body lists and local bundle, with possible overlap from other partial coverage.
