# Two entries with different edge rotations

For entries in the same B checkerboard block, the relative action has
both a corner component and four ternary edge rotations. A pair of
13-turn entries covers the entire block in 23 turns unless its relative
action is one of **145** forbidden actions. Only one forbidden action
has zero edge rotation. There are 933,120 actions in the block.

Let H be the B subgroup acting on site permutations, and let c(x) be
the shortest B-only scramble for x. For entries s1 = s2 d, a target
s1 x needs x from the first entry and d x from the second. Budgets r
and s leave a common gap exactly when

    d = y x^-1,  c(x) > r,  c(y) > s.

This gives an exact test of relative actions. Entries must first be
verified to belong to the same block, with the same frame convention.
Comparing centre colours alone is insufficient. For example, two
different entries with the same edge action always suffice at budgets
10 and 10. The table also admits most different-edge actions.

| Budgets | Forbidden | Zero-edge forbidden | Safe |
|---|---:|---:|---:|
| 10 and 10 | 145 | 1 | 932,975 |
| 9 and 10 | 53,604 | 656 | 879,516 |
| 10 and 9 | 53,604 | 656 | 879,516 |
| 9 and 9 | 869,388 | 10,860 | 63,732 |

The [physical enumeration](global_checker_mixed_offsets.py) runs BFS
on full 60-site permutations, checks the 11,520 by 81 projection
bijection, and enumerates all pairs of misses. For 10 and 10 it
checks every forbidden action by direct translation as well. The
[report](results/global-checker-mixed-offsets.json) contains the
10/10 miss scrambles, representatives and the index of the product
for each ordered pair. The independent native check and sample search
are documented in [the mixed-entry experiment](family_wave_mixed.md)
and [its sample](family_wave_mixed_sample.md).

The [kernel certificate](../../lean/Fto/Lower/GlobalCheckerMixedProducts.lean)
checks that all 1,024 packed lanes fix every physical site. The
[generator](global_checker_mixed_certificate.py) checks the association
of each lane with its two miss scrambles and representative using
full-site replay. This association is still checked outside Lean.
The [transfer theorem](../../lean/Fto/Lower/GlobalCheckerMixedOffsets.lean)
proves the gap criterion and the two- and three-entry implications.
Establishing that these 32 scrambles exhaust the actions outside radius
ten still depends on the physical BFS. This certificate does not by itself prove
that any particular full puzzle block has two suitable entries.

Reproduce from lower/h200 with Python 3 and Lean 4.37.1

```sh
python3 -B global_checker_mixed_offsets.py --check results/global-checker-mixed-offsets.json
python3 -B global_checker_mixed_certificate.py --check
cd ../../lean
lake build Fto.Lower.GlobalCheckerMixedOffsets Fto.Lower.GlobalCheckerMixedProducts
```

No new full-family coverage is credited by the offset census. The
[interleaved sample](family_wave_mixed_interleaved.md) tests actual
entries with different edge actions. Its historical overlap remains
unmeasured.

## Three entries

The [triple audit](global_checker_mixed_triples.py) finds 1,809 anchored
triples whose three pairs all have a gap, but whose joint miss
intersection is empty. Each has three distinct edge rotations. The
calculation checks the orientation and each intersection using the
full site permutations. It assumes the radius-ten miss list is complete.
The [report](results/global-checker-mixed-triples.json) contains a
digest and examples. No actual three-entry block is credited without
verified entry scrambles and alignment.
