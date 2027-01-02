# Compressed edge catalogue audit

The native catalogue is emitted by `pair_minimum.cpp --edge-census` in
lexicographic rank order. The independent audit consumes its rows and the
576 edge actions extracted from the physical symmetry group.

For each of the 19,958,400 even permutations with first entry zero, the
audit finds the smallest transported permutation beginning with zero.
For each of the 48 distinct site actions there is exactly one of its
12 label actions sending the first entry to zero. The audit checks the
actual transport, catalogue membership, and each catalogue row's
normalized orbit mass. The identity-site subgroup is transitive on labels,
so every even edge permutation can be normalized this way. The 12 choices
of first label recover 239,500,800 legal edge permutations.

The saved result includes the SHA256 of the exact native catalogue stream
and a non-cryptographic fingerprint of the complete rank map.

```sh
python3 -B lower/h200/global_checker_catalogue_audit.py
```

This is an exhaustive computational audit of the edge catalogue, not a
Lean proof of its implementation. The physical action and legality
theorems are separate. A kernel-checked link from the native catalogue
ranks and transport to the physical compressed schedule remains open.
No centre or corner coverage follows from the edge audit.

`CatalogueStripeUpper.lean` supplies the physical conditional adapter:
given a catalogue of legal factoradic edge ranks, an orbit-cover theorem
for it, and certificates for all legal positions in their owned
compressed stripes, it proves `upper 23`. This adapter compiles with
standard axioms. The native audit does not instantiate its `Covers`
hypothesis in Lean. In particular, translating native rows and action
indices to Lean's edge-rank order remains a separate obligation.

`CatalogueEdgeLocality.lean` proves that two legal states with the same
edge rank have the same edge rank after any common symmetry. Thus the
catalogue-cover obligation can be checked on one legal representative
per occupied edge rank, independently of centres and corners. This
reduces the formal linkage obligation to the edge projection. It still
requires a Lean-verified catalogue and edge transport table.
