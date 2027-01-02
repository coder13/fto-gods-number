# Constructive family snapshot 104 v1

This frozen snapshot contains 104 distinct canonical bodies, each with 11,520
fixed-body corner rows. The manifest SHA-256 is
`625dfc3076053bb98c8da7614d9089eacf48d03abcd35477dfa57e9cc61f1e5d`.

Each entry has a gzip-compressed native solution ledger and generated Lean
source. The manifest hashes the uncompressed contents. The five direct
closures in the original gap index are separate. No global diameter claim
or overlap count follows from the sum of these rows.

From the repository root, with the project Lean toolchain on PATH:

```sh
cd lean
lake env python3 -B ../upper/construct23/family_proofs.py --check --out ../upper/construct23/families/snapshots/104-v1
```

This replays the native/physical ledger, regenerates the source, and checks
each family theorem in Lean. Overlap comparisons must use the full state.
