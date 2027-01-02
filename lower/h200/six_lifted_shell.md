# Preserving mixed center assignments

Run these from the repository root. The native census uses an ARM64 C++17
compiler, a single worker and temporary files.

```sh
python3 -B lower/h200/six_lifted_shell.py
python3 -B lower/h200/six_lifted_shell.py --depth 8
python3 -B lower/h200/six_lifted_prefix.py
python3 -B lower/h200/six_lifted_prefix.py --lean
```

The first command verifies the action identities and the normal-word bound.
The second also computes the exact radius-eight lifted frontier and replays
all its entries. The last command reproduces the definitions in
[MixedPrefix](../../lean/Fto/Lower/MixedPrefix.lean). The Lean modules
build in the order LiftedFrames, MixedLift, MixedPrefix, MixedCount under
Fto.Lower. These checks do not search the complete set of meetings.

## Why the solved coloring is insufficient

Let S denote solved and T a mixed target. For a permutation V of all
sites, the solved coloring is S V and the target coloring is T V.
The six-turn packed tokens 72295267 and 71561782 from the census
use the frame and move encoding of six_mixed_witnesses.unpack.
The resulting permutations give identical S V. For the archived
10614, each permutation gives eight distinct canonical target images
when applied to all eight normalized orientations. Only two of these
images occur in both sets. Dropping one permutation can therefore lose
possible target projections, even when all orientations are used.
This does not show that a specific solution was missed.

## Lifted census

An ordinary symmetry acts on a coloring by X ↦ c X p. Let r be the
rotation with c S p = S r and A = r p⁻¹. The lift acts by V ↦ A V p.
It preserves the frame set, composes with the group law, and carries
each turn to its conjugate. For the target use T′ = c T A⁻¹, giving
T′ A V p = c T V p. A further pure recoloring can normalize the first
edge. All 576 lifted actions and their pairwise compositions are
checked in Python.

The census first takes the smallest ordinary edge image, then minimizes
the packed colored row followed by all 24 center site indices over
every edge tie. Each of the 24 cyclic corner blocks is identifiable from
its colors. Both factors of the lift have the same handedness and
preserve the corner block partition. Thus the cyclic order of lifted
corner blocks is preserved. Every edge has a distinct solved color.
The remaining 24 indices make the stored key lossless. At the final
depth one edge bucket is checked at a time. No full radius-eight
frontier is retained in memory.

| Depth | Colored frontier | Lifted frontier | Extra within layer | Distinct projections first seen earlier |
|---:|---:|---:|---:|---:|
| 5 | 9,341 | 9,341 | 0 | 0 |
| 6 | 120,275 | 120,276 | 1 | 0 |
| 7 | 1,545,862 | 1,545,965 | 90 | 13 |
| 8 | 19,851,275 | 19,855,181 | 3,034 | 872 |

The extra 3,906 rows at depth eight amount to 0.0197% of the colored
frontier. The 872 distinct earlier projections first occur at depths
4, 5, 6 and 7 with counts 3, 11, 170 and 688. These are native counts.
[MixedLift.frontier](../../lean/Fto/Lower/MixedLift.lean) proves the
conditional exact-layer rule. It needs the layer links, identity root,
witness paths to earlier layers and a normalized target. The native
table has not been certified in Lean.

## Alternative with no earlier-layer witness

A shortest word can be written in maximal axis blocks. A block uses
one signed turn or two signed turns of opposite faces in increasing
face order. An action fixing solved permutes these 32 choices and
preserves axes and block lengths. Reordering the two opposite turns
does not change their site permutation. The stabilizer of solved has
48 actions. For each such action, count fixed signed blocks on each
axis and sum products for consecutive distinct axes. Burnside averaging
gives an upper bound of 20,225,128 lifted words at eight turns.
Further relations may identify different words.

It suffices to act on the first **two** blocks, with the same action
on the rest of the word. Out of 32 × 24 ordered distinct-axis block
pairs, the checked table retains 18. Four cost two turns, eight cost
three and six cost four. With a forbidden preceding axis, there are
twelve choices at each block cost. The suffix count is therefore
W(0) = 1, W(1) = 12 and W(n+2) = 12 W(n+1) + 12 W(n).
The total at length d ≥ 3 is 4 W(d−2) + 8 W(d−3) + 6 W(d−4),
taking W(−1) = 0.

MixedPrefix.shortestPrefix proves that a shortest prefix of length at
least three can be replaced this way while preserving the remaining
solution budget at some normalized orientation. The proof checks the
generator actions on sites and every route in the two-block table.
[MixedCount](../../lean/Fto/Lower/MixedCount.lean) proves membership
and the exact list lengths symbolically. There are 20,277,216 candidate
words at depth eight, 43,815,002,112 at eleven, and 613,937,481,278
across lengths three through twelve. They count list entries per
orientation. Distinct entries may have the same image.

A complete exclusion still needs the specified orientations, a complete
opposite frontier, all shorter lengths, all relevant ties and an actual
verified separation test. The existing positive-only mixed samples
supply no negative result.
