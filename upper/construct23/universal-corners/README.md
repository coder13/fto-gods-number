# Corner correction banks

The supplied words act on labelled sites. The 725 entries in `closed.tsv`
fix all 12 edge and 24 center sites pointwise. Their corner actions are
distinct. The identity is included. Their lengths are at most 23, with
histogram 0:1, 16:34, 17:31, 18:74, 19:13, 20:8, 22:528, 23:36.

[UniversalCorners.lean](../UniversalCorners.lean) kernel-checks the lengths,
body-site preservation and distinct encoded corner actions. The native and
geometric models independently replayed all 725 words. This is a bank of
positive certificates, not a proof of optimal lengths.

## Construction and scope

The initial bank combines conjugated nine-turn corner loops with certified
pure center cycles. Two-loop cancellations give another 288 actions beyond
the initial 160. The `cancelled_bank.py` experiment additionally reduces
selected sequences of local and universal macros. Its 8,469 entries are
pairs of corner action and required monochromatic-face mask. The center
permutation of each entry is a product of within-face three-cycles. A mask
is sufficient to preserve the colored body. The geometric and native models
replayed every word on the solved body. The mask conditions themselves are
checked by site permutations in `audit_cancelled_bank.py`.

The resulting bank has 689 distinct actions with no monochromatic-face
requirement. Pairwise cancellation closure adds 36, giving 725. The largest
number of distinct corner actions available in the conditional bank for
any of the 256 abstract face masks is 1,869. These counts refer to labelled
corner actions at a fixed body and starting corner frame. They do not count
arbitrary full-puzzle solutions or establish a global bound.

[MacroCapacity.lean](../MacroCapacity.lean) proves a conditional counting
obstruction for a fixed repertoire after a body-only entrance, allowing one
entrance state per goal frame. The 725-entry bank alone has at most 8,700
outputs across 12 frames, below the 11,520 distinct corner states in the
product model. The separate 721-word result concerns the original charged
macro repertoire. Neither theorem excludes interleaving, cancellation across
other boundaries, or corner-dependent entrances.

## Reproduction

From the repository root, with fresh output paths:

```sh
python3 -B upper/construct23/universal_corners.py --output /tmp/fto-single
python3 -B upper/construct23/universal_pairs.py --single /tmp/fto-single/words.tsv --output /tmp/fto-pairs
python3 -B upper/construct23/cancelled_bank.py --output /tmp/fto-cancelled
python3 -B upper/construct23/audit_cancelled_bank.py /tmp/fto-cancelled/actions.tsv --output /tmp/fto-audit.json
python3 -B upper/construct23/close_universal.py /tmp/fto-cancelled/actions.tsv --output /tmp/fto-closed --rounds 5
python3 -B upper/construct23/emit_universal_lean.py /tmp/fto-closed/bank.tsv /tmp/UniversalCorners.lean
cd lean
lake env lean -j1 ../upper/construct23/UniversalCorners.lean
lake env lean -j1 ../upper/construct23/MacroCapacity.lean
```

The cancellation experiment uses the committed `union.tsv` as its initial
bank. The preceding pair step regenerates that file as `/tmp/fto-pairs/union.tsv`.

## Expanded fixed-body bank

Four passes conjugate the current bank by ≤2 ordinary turns and reduce
commuting and same-face turns. The bank grows from 725 to 1,966, 2,334,
2,410 and 2,428 actions. Cost-preserving symmetry closure gives 2,645;
one pairwise cancellation pass gives 2,651. The final costs are 0:1,
16:160, 20:5 and 22:2,485. All output words were checked in the native
and geometric models. [ExpandedCorners.lean](../ExpandedCorners.lean)
checks body preservation, length, and distinct corner codes.

This reaches 2,651 of the 11,520 corner site actions. Only 161 entries
cost at most 18, including identity. The wider bank alone does not
certify a global bound. The intermediate banks and source links are in
`expanded/`.

```sh
python3 -B upper/construct23/conjugate_universal.py upper/construct23/universal-corners/closed.tsv --output /tmp/fto-conj1
python3 -B upper/construct23/conjugate_universal.py /tmp/fto-conj1/bank.tsv --output /tmp/fto-conj2
python3 -B upper/construct23/conjugate_universal.py /tmp/fto-conj2/bank.tsv --output /tmp/fto-conj3
python3 -B upper/construct23/conjugate_universal.py /tmp/fto-conj3/bank.tsv --output /tmp/fto-conj4
python3 -B upper/construct23/symmetry_universal.py /tmp/fto-conj4/bank.tsv --output /tmp/fto-sym
python3 -B upper/construct23/close_universal.py /tmp/fto-sym/bank.tsv --plain --output /tmp/fto-pair --rounds 1
python3 -B upper/construct23/emit_expanded_lean.py /tmp/fto-pair/bank.tsv /tmp/ExpandedCorners.lean
cd lean
lake env lean -j1 ../upper/construct23/ExpandedCorners.lean
```
