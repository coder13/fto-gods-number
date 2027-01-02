# Edge restriction on A-only extensions

The [enumeration](family_wave_mixed_structure.py) applies every A-only
scramble through four turns to the identity and canonicalizes its edge
permutation under all 81 B edge rotations. It compares the unnormalized
edge permutations within each orbit.

| Maximum A turns | Scrambles | B edge orbits | Orbits with different raw edges |
|---|---:|---:|---:|
| 0 | 1 | 1 | 0 |
| 1 | 9 | 9 | 0 |
| 2 | 73 | 33 | 0 |
| 3 | 585 | 65 | 0 |
| 4 | 4,681 | 81 | 0 |

Because all twelve edge labels are distinct, equality is invariant under
relabeling the starting edges. Thus for a fixed starting edge permutation,
A-only extensions through four turns cannot produce two different edges
in the same B edge orbit. This explains the zero mixed-edge pairs in the
[held-out sample](family_wave_mixed_sample.md) within each source list.
Different source edge permutations are not subject to this argument.
A generator supplying independent initial edge permutations could
still produce useful mixed-edge pairs. No new coverage is credited.
