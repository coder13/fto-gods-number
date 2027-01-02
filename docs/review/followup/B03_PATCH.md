# Removing the entire B03 symmetry orbit from the 21-turn obligation

**The original fixed-side cover can tolerate this particular hole.** This is a conditional reduction. Let T be all physical states whose fixed-side palette belongs to the 6,912 selected assignments. Let O be the full 576-image orbit of the state [B03](B03.tsv). If every state of T outside O is solvable in 21, then every state is solvable in 23. The same implication holds separately for either choice of fixed side. This does not assert the premise.

## Finite check

B03 has a 23-turn solution `b4734f2f1c2d09ca46a5a30` in the supplied native frame, by moving to B04 and using a transported 21-turn word. The geometric and native replays agree. Its 576 images split 288 per fixed side, with only one selected side per image. In a named frame it falls in slice 12 (zero-based). The [literal example](B03-forced.json) gives the site permutation and color map.

All starts can enter T in ≤2 moves by the [original palette check](../upper-here/README.md). A start that loses every entrance when O is deleted must therefore be within two moves of some member of T ∩ O. Move that endpoint by a paired symmetry to the named example Y. The symmetry preserves goals, moves and the selection rule up to exchanging the sides.

There are 225 distinct actions of length ≤2 after identifying equal full site permutations. For each action a form the start Y a⁻¹. Re-enumerate all 225 actions from that start. Of the 225 starts, 219 have some entrance on the same side into T outside O. Of the other six, five have only a two-turn entrance to Y and one has only a single-turn entrance. The five forced actions are `fa`, `0f` (also `f0`), `d6`, `38`, `24`. The one-turn action is `6`. They have 2, 7, 3, 4, 11 and 3 alternatives, respectively, on the opposite side outside O. This last statement is about entrances only.

I found a direct solution of length 22 for the first start, and length 23 for each other start. The six solutions transport to **1,728 distinct starts per side**, 3,456 total. The starts are disjoint across sides. Each transported word was checked in both the native and physical sticker models. This handles every start losing its last entrance when deleting O alone. Multiple deleted orbits can jointly remove all entrances for additional starts. Their losses must be recomputed by intersection, even if each separate exception was repaired.

## Verification

Run from the review workspace with the existing FTO checkout. The replay reads the saved words and does not launch a solver.

```sh
python3 -B followup/B03_scope.py
python3 -B followup/B03_patch.py
```

[Replay log](B03_patch.log) · [Fixed side 0](B03-bypass-side0.tsv) · [Fixed side 1](B03-bypass-side1.tsv) · [Five two-turn cases](B03-six.json) · [Single-turn case](B03-extra.json)

The positive searches used the local CPU target solver and the review's six-run join. A failed bounded probe supplies no exclusion. All implications here hold regardless of the separate exhaustive B03 decision.

## Decision after completion, 10:51 UTC

The shared native decision completed all 16 B03 shards without a meeting. The project [receipt audit](B03-native-audit.json) and an [independent accounting check](B03_receipts.log) both report 416,888 disjoint buckets, with 216,004,539,696 left and 57,898,346,017 right arrivals. There were 39 buckets with multiple right passes. The 57,908,492,947 actual right visits include the rereads. The separate accounting check verifies source hashes, case, bucket membership, non-overlap, visits, depth counts and total masses. It does not independently reimplement the native join.

**Conditional on native search correctness, B03 needs 22 or 23 turns.** This refutes the original universal 21-turn obligation on slice 12, and the five forced two-turn predecessors refute the unmodified fixed-side plan. The patched sufficient condition above survives. The other 80 of 96 selected B neighbors have dual-replayed 21-turn solutions. No diameter change follows.

For the saved B decision directory `$B_DIR` in `lower/h200/center-fibers-audit/boundary-b`, audit without restarting the search.

```sh
python3 -B followup/B03_receipts.py "$B_DIR"
python3 -B "$B_DIR/audit_v2.py" "$B_DIR/decision"
```
