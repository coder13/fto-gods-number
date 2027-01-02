# Long head, short tail

The generator uses an A zero-trit core of at most 10 moves, followed by
any representative of a radius-3 unrestricted edge signature, followed
by a B zero-trit core of at most 10 moves. Thus the head costs at most
13 and the tail at most 10. All moves are charged.

The head varies with both its A centre signature and its unrestricted
edge signature. The B tail fixes the edge and B-centre projections.
Equal final states first imply equal middle edge signatures. Undoing
that middle on the stable B-centre projection recovers the left
signature. The paired-corner lemma then recovers the B core index.
The argument uses full physical colours, including repetitions.

`LongHeadShortTail.lean` proves `family_injective` and `family_cost`
for the signature-range parameters, and `csig_tip` links the visible
centre reading to the certified shell permutation. The finite native
audit finds 11,520 short shell indices, 11,520 distinct visible centre
signatures and 1,585 unrestricted radius-3 edge signatures. This
corresponds to 210,345,984,000 distinct fixed-frame states from solved
frame 0 under the native cardinality checks. The kernel has not checked
those numerical cardinalities. No full-product traversal is needed.

This does not establish coverage of a named slice or novelty relative to
other families. In particular the earlier B-only middle count must not
be added to this one without an explicit inclusion/overlap proof.

Run `PYTHONPATH=upper/construct23 python3 upper/construct23/long_head_short_tail_audit.py`
from the repository root. Compile IndependentPricedRuns, then
LongHeadShortTail with existing construct23 dependency oleans and
lean/.lake/build/lib/lean on LEAN_PATH. The theorem axioms are
propext, Classical.choice and Quot.sound.
