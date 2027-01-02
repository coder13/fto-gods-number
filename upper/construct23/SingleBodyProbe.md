# Physical separation for one priced endpoint

`SingleBodyProbe.concrete` proves that the first frozen ExtendedCorner endpoint
and its affordable corner words, transported by all paired symmetries, give
116,928 distinct legal states with solutions of at most 23 moves. This is
203 affordable words × 576 actions. The seven-site fingerprint separates the
576 transformed bodies. The corner-bank separation and symmetry injectivity
then distinguish the full states. The cost includes the endpoint word.

`SingleBodyProbeData.lean` supplies proposed fingerprint values. The kernel
checks each physical action against those values in 12 rotation batches and
checks that the values are distinct. The generator is convenience tooling;
its correctness is not a premise of the theorem.

Build SingleBodyProbeData and SingleBodyProbe serially with the same
ExtendedCorner dependencies used for SymmetricCornerFamily. The checked
axioms are propext, Classical.choice and Quot.sound.

This proves one endpoint's transported family. It does not show that different
endpoints have disjoint symmetry orbits, nor that these states are new relative
to other inventories. The 29-endpoint extension still needs cross-endpoint
physical separation. The native seven-site census found 16,704 distinct
fingerprints, but that census has not been linked to a kernel proof.
