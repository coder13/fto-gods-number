# Capacity of a short alternating suffix

Consider routes from any of 12 goals with an arbitrary prefix of at most
D turns, followed by at most k alternating checkerboard runs, at total
cost at most T. If the suffix exceeds T−D, move its initial excess into
the prefix. The remaining suffix still has at most k runs.

Let W(D) count shortlex-filtered prefix spellings through D. Let H_k(r)
count k-tuples of labelled subgroup actions with combined shortest
checkerboard cost at most r, allowing identity padding. The same native
histogram holds for both boards. The verified symmetry images preserve
the goals and move set and either preserve or swap the two boards, so
they add no further choices beyond the 12 goals and two starting boards.

An optimistic upper bound is

    12 × 2 × W(D) × H_k(T−D).

The script evaluates all D in 0…T. The first D not excluded by this
bound is shown below. It establishes a necessary condition for this
route class, with no guarantee of actual coverage.

| Suffix runs | Global T=23 | All 24 named slices at T=21 |
| ---: | ---: | ---: |
| 1 | D ≥ 15 | D ≥ 11 |
| 2 | D ≥ 11 | D ≥ 6 |
| 3 | D ≥ 8 | D ≥ 2 |

For example, with two suffix runs and D≤10 the best global bound is
48.604% of the native census. With three suffix runs and D≤7 it is
69.464%. For one suffix run and D≤10, the count is below four named
slices, so it cannot cover the 24 disjoint selected slices.

These thresholds concern a restricted decomposition. They do not prove
the existence or absence of unrestricted 23-turn solutions. The native
legal-product census, subgroup BFS and verified shortlex identities
remain computational premises.

Reproduce from `lower/h200` with

```sh
python3 -B center-fibers-audit/alternating_suffix_capacity.py
```
