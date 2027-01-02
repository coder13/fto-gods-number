# What Lean checks for the lower-bound search

[The Lean entry point](../lean/Fto/Lower.lean) gives two ways to exclude
solutions through 23 turns for one legal regular FTO state. Both are
conditional. **No depth-23 exclusion has been certified here.** For the
worker, job format and resource estimates see the [H200 guide](h200/README.md).

Run from the repository root with the Lean toolchain specified in
`lean/lean-toolchain`.

```sh
cd lean
LEAN_NUM_THREADS=1 lake build Fto.Lower
LEAN_NUM_THREADS=1 lake env lean --run Fto/Lower/Smoke.lean
```

The build checks the proofs, including two small examples. The separate
runtime check uses the full native sticker model and no radius filters.
For base `021` it accepts one reported corner row through depth four,
replays a solution for that row, rejects an empty report at depth three
and constructs a second legal row outside the report. This is also the
first example in [the worker tests](h200/test.py). The runtime check
does not enter the proofs.

## How to use the theorems

All names below are in `Fto.Lower` unless qualified. [Fto.Model](../lean/Fto/Model.lean)
defines the actual metric with 16 native directed moves, repeated
same-colour centre labels and 12 solved frames. `Fto.within s n` includes
the empty word and every length up to and including n.

* **Ordinary search.** Apply [`exclude23`](../lean/Fto/Lower/Search.lean).
  Supply `body s = b`, `Fto.legal s`, a safe gate, a complete
  `Tree pass out 23 b []` and `¬ out (corners s)`. For an unfiltered
  search the gate always passes. [`filters_safe`](../lean/Fto/Lower.lean)
  builds the safety proof for the radius filters described below.
* **With `--orbit`.** Apply [`exclude23_orbit`](../lean/Fto/Lower.lean).
  Supply the radius seeds, body and legality facts, any depth-zero
  hits, and one depth-22 tree per minimal first move. Each tree starts
  with an empty prefix and pulls a reported key back through its first
  move. The missing corner must stay missing after expanding all raw
  hits by the starting body's stabilizer.
* **Result.** Both routes conclude `¬ Fto.within s 23 ∧ ¬ Fto.upper 23`.
  This would give distance at least 24. To prove distance exactly 24
  also supply a word of length at most 24 reaching a solved frame.
  No global upper-bound hypothesis is used.

## Why the reduction works

| File and result | What the proof covers |
| --- | --- |
| [Normal](../lean/Fto/Lower/Normal.lean) · `normalize`, `allow_table` | Among shortest words to the same endpoint minimize a weighted face sum. Repeats shorten and inverted opposite pairs lower the sum. The acceptance table agrees with direct permutation comparison for every move pair. |
| [Batch](../lean/Fto/Lower/Batch.lean) · `batch_iff` | Moves preserve sites 0–23 and 24–59 separately. Each projected hit determines the unique initial corner row by reversing the path on the matching frame. One projected search serves all legal rows sharing the body. |
| [Packed](../lean/Fto/Lower/Packed.lean) · `Packed.hit_iff`, `Packed.pack_act` | Subtracting 24 from body sites and labels gives 36 values in 0–35. Projected moves and the six symmetry generators agree with their native actions. |
| [Witness](../lean/Fto/Lower/Witness.lean) · `first_edge`, `legal_witness` | Site 24 uniquely identifies the possible frame. The remaining sites still need comparison. The seed `[0,1,2,12]` repeated nine times fixes each body site. Concatenations of conjugates preserve the body. A replay matching the requested corners gives legality. |
| [Reverse](../lean/Fto/Lower/Reverse.lean) · `suffix_hit` | Explicit generator paths reduce all 12 × 16 frame and first-move pairs to frame 0 and move 0. Normalize only the tail after transforming. A negative test then excludes every corner completion at the queried budget. |
| [Orbit](../lean/Fto/Lower/Orbit.lean) · `stable_images`, `ties` | Every test of the set of scores across the 576 native symmetry indices is invariant. One may use the minimum pair of edge rank and centre hash. After one transporter, the stabilizer of the representative edge row supplies all tied images. |
| [Search](../lean/Fto/Lower/Search.lean) · `tree_complete`, `safe_distance` | Every passing node records all matching frames, including at the cutoff. Every allowed child is covered, including after a hit. Extra distance cuts need zero at every goal and a decrease of at most one per turn. Safe gates can be intersected. |
| [Stabilizer](../lean/Fto/Lower/Stabilizer.lean) · `minimal_represents`, `representative_complete`, `expanded_rows` | Numeric minima of directed first moves suffice. The second move is unrestricted. Recover all skipped hits by acting on the corner rows with the body stabilizer. |
| [Shards](../lean/Fto/Lower/Shards.lean) · `join_slices` | For any common in-range prefix numbering and positive shard count, the half-open floor-divided ranges cover every split prefix. Shorter hits are required on shard zero. Complete slice checks imply the full tree obligation. |
| [Check](../lean/Fto/Lower/Check.lean) · `audit_sound`, `tiny_exact`, `seed_smoke` | A Boolean replay can discharge small tree obligations. The kernel verifies distance three for base `021` and excludes lengths zero and one for the legal seed. |

## What a run still has to establish

1. **Filter content.** For every active radius d, `Seeded` requires a
   positive query for the frame-zero body and every projected path of
   length 1 through d beginning with move 0 and having a normal tail.
   The first pair is unrestricted. False positives increase work and
   are safe. Missing insertions or inconsistent lookup keys can cause a
   false exclusion.
2. **Search coverage.** `Tree` and `Slice` are mathematical requirements
   on the visited branches and emitted set. A replayed hit establishes
   that one corner was covered. It cannot establish absence of omitted
   branches or hits. Counts and receipt hashes alone do not discharge
   these obligations.
3. **Implementation agreement.** The proofs do not verify the C++,
   Python, CUDA, generated binary tables, rank arithmetic, fast transporter
   index, bit writes, memory transfers or receipt parser. The fast path
   needs an edge rank injective on the edge orbit and the complete
   stabilizer. The orbit argument is independent of the order in which
   the 576 images are stored.
4. **Witness.** Give the actual scramble or a checked seed recipe for the
   missing row. No theorem here needs or proves the Python census of
   11,520 reachable corner rows. A single legal missing row is enough.

The reductions rely on the native move and frame data already in the
repository. Finite proof checks use the Lean kernel. No new axioms or
native decision shortcuts are used. The large search receipts currently
have no automatic translation to proofs of `Seeded` and `Tree`.

## Symmetric depth-23 experiment

[Reverse.lean](../lean/Fto/Lower/Reverse.lean) now also proves
`seeded_of_pairs`. A stable test supplied with the root, the one-turn
case and six two-turn prefixes followed by normal suffixes satisfies
the original seeded-filter hypothesis. In the opposite direction
[Mixed.lean](../lean/Fto/Lower/Mixed.lean) verifies that the specific
mixed-centre body admits the six forward pairs. These are independent
uses of symmetry. The reverse reduction works for any starting body.

[Singletons.lean](../lean/Fto/Lower/Singletons.lean) checks the legality
and the exact noncorner coordinates of two highly symmetric positions
on this body. It also checks that for each of these candidates every
symmetry fixing the body fixes the whole position. Hence `Mixed.direct`
only needs the absence of the candidate's own row from the raw output,
as well as the safe test and exhaustive trees. Neither the symmetry proof
nor the legal scramble excludes a shorter solution.

## Exact boundary and concrete extension checks

[Extend23](../lean/Fto/Lower/Extend23.lean) proves that a 23-turn bound
is equivalent to checking all outgoing moves from every legal state
at exact distance 23. The forward direction is immediate. The converse
extends a scrambled path one move at a time. For endpoints with a
solution through 22, undoing the new turn costs at most 23. For the
remaining endpoints it applies the boundary hypothesis.

[UniversalJoin](../lean/Fto/Lower/UniversalJoin.lean) gives sufficient
conditions for a checked negative answer for any legal position. Its
solved-side list has 613,937,481,551 words. The other side checks the
initial key and 43,815,002,112 length-eleven words for each required
normalised image. A complete insertion proof, invariant keys and verified
absence on every required query remain necessary. No such negative
certificate is supplied here.

[ThresholdCover](../lean/Fto/Lower/ThresholdCover.lean) combines old
and fresh positive proofs across partially covered corner sets.
[The extension examples](../lean/Fto/Examples/Extend23.lean) check all
64 paths, including cases omitted by the symmetry filter. Reproduce
with `bash lower/h200/verify_extensions.sh`.
