# Capacity of a bounded-anchor checkerboard forest

The variable-anchor proposal takes any state within D moves of a goal
and then its full B orbit, charging at most 11 additional moves. The
paired symmetry images are allowed too.

The native symmetry audit checks all 576 actions. Each permutes the move
alphabet and the 12 goals, and maps the B alphabet to either A or B.
Consequently the set of all anchors within D of any goal is already
closed under these actions. We need only count the two possible
checkerboards, with at most 933,120 endpoints per anchor and board.
Multiplying by 576 again would count already included anchors.

Let W(D) be the number of access spellings of length at most D that
survive the verified shortlex identity filter. Every labelled action has
a shortest shortlex-least spelling that survives. Thus the number of
distinct anchors is at most 12 W(D), and the entire forest has at most

    12 W(D) × 2 × 933,120

physical states, before removing collisions.

| Anchor budget | Total uniform charge | Forest upper bound |
| ---: | ---: | ---: |
| 10 | 21 | 3,855,407,159,550,412,800 |
| 11 | 22 | 49,652,875,356,887,715,840 |
| 12 | 23 | 639,467,559,897,708,810,240 |

At D=12 the upper bound is 0.169666% of the native fixed-frame census.
It rules out this uniform-charge forest as a universal global proof.

At D=10 the bound is smaller than four named slices. The frozen manifest
has 24 distinct palettes on the same side, hence 24 disjoint slices of
1,019,744,590,233,600,000 states each. At most three can be covered in
full by this D=10 forest, even if every covered state falls in those
slices. Thus this uniform 10+11 rule cannot prove all selected slices
within 21 moves.

The D=12 global veto includes any choice of B action, since every such
action already has an 11-turn representative. The D=10 slice veto applies
to that anchor limit. A 21-turn strategy allowing longer anchors with
cheaper B actions is outside that slice veto. Multiple alternating
checkerboard runs and other certificate families also remain open.
This does not disprove the 23-move conjecture. The census, subgroup BFS, symmetry tables and verified
shortlex identities are computational premises.

Reproduce from `lower/h200` with

```sh
python3 -B center-fibers-audit/variable_b_forest_capacity.py
```

## Costed split

Allow an arbitrary prefix of at most D moves from a goal, then one
checkerboard-only suffix, with total at most T. For D ≤ T, this class is
contained in the split with prefix ≤ D and suffix ≤ T−D. If the suffix
is longer, move its initial excess into the prefix. Let H(r) count
labelled checkerboard actions of shortest cost at most r. The upper bound
is therefore 12 × 2 × W(D) × H(T−D), with symmetry absorbed as above.

| T | D | Suffix cap | Upper |
| ---: | ---: | ---: | ---: |
| 21 | 10 | 11 | 3,855,407,159,550,412,800 |
| 21 | 11 | 10 | 49,651,172,583,384,393,216 |
| 23 | 13 | 10 | 8,235,268,247,088,443,937,792 |
| 23 | 14 | 9 | 105,780,786,761,673,693,671,040 |
| 23 | 15 | 8 | 1,118,918,671,017,016,369,490,640 |

At T=23, even D=14 has a ceiling of 28.0662% of the global census.
This class therefore needs D at least 15 to avoid the counting
obstruction. The D=15 upper exceeds the population and is inconclusive.
At T=21, D=10 cannot cover all 24 named slices, while D=11 is not
excluded by this bound. These are necessary conditions for the specified
one-suffix route only.
