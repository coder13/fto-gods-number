# Variable-anchor B-orbit certificates

`BOrbitKey.lean` extracts the physical checkerboard-key faithfulness
proof from Family215. `BOrbitForest.lean` uses it to show that each
legal anchor has exactly 933,120 distinct physical B-reachable states.
The B diameter is 11. If an anchor has a solution within n, its whole
B orbit has solutions within 11+n, by reversing a charged B word.

For a list of prefixes of length at most n, `prefix_spec` certifies
all their B orbits jointly if the lists of four physical B-ring sums
are distinct. Each ring sum is invariant under a B move. This is a
sufficient disjointness test. Equal sums do not imply equal orbits.
The count is in framed physical states, without quotienting by rotations.

`MixedPrefixForest.lean` contains a concrete prefix manifest. The
first 173 entries agree with the selected A-only prefixes through
length 3. The next 88 are A–B–A triples with different signatures
from the baseline and one another. Lean verifies the physical
signatures and prefix lengths. Together the 261 disjoint B orbits give
243,544,320 legal framed states within 14 turns. The 88 additions
contribute 82,114,560 states relative to this baseline. There is no
claim of novelty relative to other project inventories.

Build the dependencies in order with the existing upper-module
olean directory on LEAN_PATH, then run serially

    lean -j1 upper/construct23/BOrbitKey.lean
    lean -j1 upper/construct23/BOrbitForest.lean
    lean -j1 upper/construct23/MixedPrefixForest.lean

The kernel checks report standard axioms only. The manifest was
selected by enumerating A-only prefixes through depth 3 and all
A–B–A triples, retaining one representative per ring-sum signature,
with the A-only selection kept first. Selection is untrusted and the
manifest is checked independently by Lean.

## Limits

This is a family of short-prefix/B-tail presentations. It does not
show that every legal position is in the forest. Ring sums are a
coarse separator, so different B orbits may be omitted. No
symmetry multiplier or global novelty is claimed. The coordinator's
costed-access capacity bound separately rules out this uniform
11-turn-tail architecture as a global proof even with all short
anchors and symmetry images.

## Individually priced keys

The coordinator's capacity bound rules out the uniform full-B-tail
architecture as a global proof. `priced_forest_spec` instead accepts
a key list per prefix and a short B-word certificate per key. It
charges the actual certified radius plus prefix length against the
chosen budget. Distinct prefix signatures and distinct keys within
each list prove physical disjointness. `shortKey_hit` connects
certified shell bits to the short-word premise. The theorem gives an
exact sum of key-list lengths, without multiplying by 933,120.

This is a soundness interface for supplied lists. It does not establish
that the lists cover a named slice or yield global coverage. Equal
ring sums can hide separate orbits, so a richer separator may be
needed. The earlier uniform-orbit example is not new coverage
relative to a separately held global inventory.

The generic `priced_forest_spec` accepts any key invariant under
physical B moves. `priced_class_spec` uses exact non-reachability
between anchors instead. `orbitClass_eq` proves that equality of
the predicate-valued orbit keys is exactly B-reachability. That
logical key is not an efficient executable encoding. A scalable
certificate still needs a concrete invariant or a physical
non-reachability proof, along with the actual short-key lists and
their charged witnesses.
