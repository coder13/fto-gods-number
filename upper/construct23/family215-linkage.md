# Family 215 physical linkage

`Family215.covered` proves the stated 23-turn sufficient condition in the
solved physical frame. The prefix is an actual A word of length ≤10; the
two middle moves cost two. `CheckerSideSwap.eleven_native` replaces the
entire B suffix by a word of length ≤11 with the same physical endpoint.
Reversing the resulting word gives the solution. Noncommutation and the
A/B restrictions are part of the family predicate; soundness does not need
the noncommutation restriction. `short_presentation` and `b_orbit_iff`
also link the arbitrary B suffix to its radius-11 presentation.

`normalizer_iff` states the exact conditions for a canonical block key:
invariance under each B move on legal states, and a full-state B path from
each legal state to the representative named by its key. Under these
conditions key equality is equivalent to physical B reachability. The
native normalizer is not proved to satisfy these conditions here.

Remaining finite obligations for the native census are the physical
interpretation of its packed key, B-reachability of the normalization
steps, invariance on every B generator, and a free-action proof or exact
stabilizer pricing for the relevant physical blocks. The sorting result
(44,788,224 distinct new blocks, disjoint from 933,120 direct blocks)
remains native evidence. The 1,152 sampled normalization checks do not
replace these universal obligations. With the native freeness premise,
the reported union has 42,663,500,513,280 fixed-frame states. It is not a
global novelty or a universal diameter result.

Lean 4.37.1 kernel checks of the physical cost and abstract normalization
theorems passed with standard axioms. No native census was rerun.

`all_pairs` additionally invokes the existing shell witness theorem to
realize every abstract pair `(Shell.Index, Algebra.Edge)` simultaneously
at cost ≤11. This is stronger than separate corner and edge diameter
claims. Its application to the native projected permutation codec still
requires identifying the two coordinate systems. It does not establish
that every native packed key is canonical or that all counted blocks are
distinct.

`labelled_key` proves that on the identity-labelled 60-site state,
equality of checkerboard endpoints is equivalent to equality of the
corner action and four trits. Together with `all_pairs`, this gives a
kernel-checked faithful joint-coordinate realization for the existing
abstract checkerboard model. It does not certify the separate native
normalizer's bit packing or sorted key census. For colored legal states,
a separate freeness argument is still necessary.

`legal_key` strengthens `labelled_key` to any legal colored physical
state. It proves injectivity of the two-sticker tip tags by closure under
all moves and uses `LegalEdges.legal_injective` for the edge rings.
Consequently distinct realized (corner action, trits) pairs give distinct
endpoints on each legal base. Together with `all_pairs`, this supplies the
faithfulness and simultaneous realization ingredients for a 933,120-element
B orbit, once distinctness of the 11,520 shell permutations and the
native-to-shell identification are established. The latter obligations
have not been inferred from the sampled controls.

The embedded `Family215Native` snapshot now checks every native move
byte against `src` and the native solved row against `solved`. The
embedding script records the source file digest. `run_agrees` transfers
arbitrary native words. `Family215Codec.middles_spec` and
`middles_length` check that the native A/B move lists and the 48 signed
noncommuting middle pairs match the physical definitions. This links the
model and middle-pair enumeration. It does not verify the C++ sort or the
full packed normalizer.
