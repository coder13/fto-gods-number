# A lower bound on uniform center-pair source obligations

Suppose a 23-turn proof assigns a complete source fiber to each target center pair. A fiber fixes both center colorings and leaves the edges and corners unrestricted. A source certified at uniform cost d can supply a target by a fixed word of at most 23 − d moves. Allow free use of every paired symmetry and arbitrary reuse of the same source.

Benchmark's native center count rules out any uniformly solved source through depth 19. The sum of the independent spherical maxima through 19 is only 374,906,636,186 words. A complete fiber contains 2,759,049,216,000 full states. At 20, just ten orbits, containing 3,024 named pairs, have enough words even before removing duplicate endpoints. Grant every one of them in full.

There are at most 2,913 distinct center actions through three moves. Thus these sources can serve at most 8,808,912 named target pairs or 29,130 target orbits. Conjugation preserves the move alphabet, so a source orbit has at most as many target orbits as there are suffix actions. The remaining source costs 21, 22 and 23 permit only 225, 17 and 1 center actions respectively. In particular, if nᵢ counts source orbits by cheapest certified uniform cost, then

    225 n₂₁ + 17 n₂₂ + n₂₃ ≥ 237,227,020 − 29,130 = 237,197,890.

Consequently at least **1,054,213 source center-pair orbits** outside the free contribution are needed. Counting raw pairs in parallel gives at least ⌈(136,604,160,000 − 8,808,912) / 225⌉ = **607,090,450 named source pairs**. The projected obligations alone contain at least **2,907,972,968,947,200,000 paired full-state orbits**, by dividing by the maximum orbit size 576. This is a bound on the represented population. Shared calculations or symbolic proofs could cover many of these orbits at once.

The argument concerns whole-fiber transfers with additive charges. It does not apply when different edges or corners are sent to different partially certified sources, or when a direct proof uses no such decomposition. It is not a runtime or distance bound.

The [audit](uniform_center_floor.py) reads the benchmark's saved native counts, checks their total mass against the axis recurrence, re-enumerates the projected suffix balls and verifies conjugacy on the 576 paired actions. The underlying distribution over all center orbits remains a native computational premise. Run it with the benchmark's overnight-two-run/return-transports directory as its argument. [Check output](uniform-center-floor.log)

## Sharpening from the ten eligible representatives

Starting from Benchmark's ten recorded representatives, the audit independently applies every word action through radius three at sticker level, then partitions the resulting pairs under all 576 symmetries. This reproduces the exact neighborhood of **6,016,896 named pairs in 10,476 orbits**, including the full stabilizer histogram. These counts still grant every eligible source in full. They give the stronger inequality

    225 n₂₁ + 17 n₂₂ + n₂₃ ≥ 237,216,544.

The resulting minimums are **1,054,296 source orbits**, **607,102,859 named source pairs** and **2,908,032,408,255,744,000 paired full-state orbits** beyond the grant. This refinement uses the same native eligibility premise and applies only to the same uniform transfer architecture.
