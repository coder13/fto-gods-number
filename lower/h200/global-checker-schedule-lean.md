# Finite target scheduling

`lean/Fto/Lower/TargetSchedule.lean` proves the mixed-radix index is
injective and surjective for 416,888 edge indices, two 369,600 colour
indices and 11,520 corner indices. It proves unique shard ownership for
any function into a finite shard set, so a noninjective body hash does
not lose targets. Filtering canonical indices preserves coverage. The
conditional `normalized_coverage` theorem combines shard certificates
with a normalizer that preserves solvability.

The physical realization remains an obligation. In particular, the
Lean file does not prove that the native edge index is complete, that
colour/corner ranks enumerate legal states, that the 576 actions are
the required goal-preserving symmetries, or that the native
canonicalizer and hash agree with the abstract functions. Nor does it
supply certificates for the unsearched targets. Nonfree edges and
corner stabilizers must be handled by the canonical predicate. The
native enumeration and group checks are documented separately in
`global_checker_target_ownership.md`.

Compile with the project Lean toolchain. The three main indexing and
conditional coverage theorems use only propext, Classical.choice and
Quot.sound.

`TargetPhysicalSchedule.upper23` connects the conditional schedule to
the actual `Fto.upper 23` proposition using the proved
`Symmetry.expand` theorem. Its inputs explicitly require a bounded
canonical index for every legal state, a symmetry transporting the
representative to that state, and a physical 23-turn certificate for
every canonical index in every shard. These inputs are not yet proved
for the global native enumeration. The theorem compiles with only
propext, Classical.choice and Quot.sound.

## Concrete symmetry normalization

`PhysicalNormalizer.lean` constructs a representative by minimizing an
injective base-60 physical-state rank over the actual 576 symmetry
indices. It proves that two bounded states have the same representative
exactly when they are in the same generated symmetry orbit, including
nonfree cases. It proves idempotence, a transporter in the reverse
direction, and equivalence of the physical turn budget before and after
normalization. The construction uses the proved symmetry tables and
standard axioms.

This rank is a physical-state rank, not the compressed edge/colour/corner
index in the native scheduler. Relating the two orderings and proving
the native enumerator complete remain open. No global certificates are
created by normalization.

`PhysicalLexRank.lean` proves that the base-60 rank with the site
order edges, centres, corners compares exactly by the first differing
native-priority site. It proves this rank injective on bounded states
and proves that the selected representative is minimal in its physical
symmetry orbit under this order. The compressed index mapping and
the native enumerator's completeness remain separate obligations.
