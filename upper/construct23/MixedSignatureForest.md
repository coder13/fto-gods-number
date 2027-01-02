# Joint tip and ring signatures

The B moves rotate each of four physical rings and permute the
12 tip indices simultaneously in all three rows. The ring key
records the least cyclic encoding on each ring. The tip key sorts
the 12 joint three-row readings. Both are invariant under B
moves, even when colors repeat. Their packed concatenation is a
sufficient separator. Equal signatures do not imply equal orbits.

`MixedSignatureExamples.certified` checks 1,329 distinct B orbits,
each with 933,120 legal framed states. The resulting 1,240,116,480
states have solutions within 14 turns. The 786 extra prefixes add
733,432,320 states relative to the 543-prefix cyclic-ring forest.
These are framed counts, with no claim of novelty against other
inventories or of coverage of a full slice. The prefix list is a
selection from words of length at most three, not an exhaustive
classification of B orbits.

The kernel checks strict gaps after a permutation-certified merge
tree. The sorting algorithm need not be assumed correct for
distinctness. No native decision procedure is used in the proof.
The selection script is untrusted and only reproduces the manifest.

Build dependencies as for BOrbitForest.md, then compile serially
with the output directory on LEAN_PATH. In the repository root use

    lean -j1 -o "$OUT/SignatureSort.olean" upper/construct23/SignatureSort.lean
    lean -j1 -o "$OUT/SignatureMerge.olean" upper/construct23/SignatureMerge.lean
    lean -j1 -o "$OUT/TipMultisetKey.olean" upper/construct23/TipMultisetKey.lean
    lean -j1 -o "$OUT/MixedSignatureForest.olean" upper/construct23/MixedSignatureForest.lean
    lean -j1 -o "$OUT/MixedSignatureExamples.olean" upper/construct23/MixedSignatureExamples.lean

Also build CyclicRingKey, CyclicPrefixForest, CostedPrefixBall and
TwoPricedRuns from this directory when rebuilding their imports.
To reproduce the untrusted prefix selection, build
CyclicPrefixForest first, then run

    mkdir -p /private/tmp/fto-signature-export
    lean -j1 --run upper/construct23/ExportSignatureModel.lean /private/tmp/fto-signature-export
    python3 upper/construct23/select_signature_prefixes.py /private/tmp/fto-signature-export

## Further scope

CostedPrefixBall.endpoints_iff characterizes listed prefixes followed
by arbitrary B tails with total cost bounded individually. Its
filter is a logical specification and does not assert a feasible
full enumeration. TwoPricedRuns.route_iff gives the corresponding
physical equivalence for two independently priced B runs separated
by a fixed word. Distinctness between routes still requires a
separator or an explicit disjoint ownership rule. The uniform
full-B-tail forest alone cannot establish a global bound, as the
separate capacity vetoes show.
