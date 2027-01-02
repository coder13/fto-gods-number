# Conjugate intersections for checkerboard runs

For a fixed middle run b in H_B, products a b c with a,c in H_A
have fibres indexed by H_A ∩ b H_A b⁻¹. In particular, if this
intersection is trivial, all |H_A|² pairs produce distinct labelled
permutations. With distance restrictions, the same injectivity holds.
For nontrivial intersections, dividing a truncated pair count by the
intersection size is generally invalid because some equivalent pairs
can exceed the turn budget.

The bounded probe enumerates both native 60-site checkerboard groups
and tests b⁻¹ a b membership for every a in H_A. It finds

| distance of b | tested | intersection sizes (size: count) |
| --- | ---: | --- |
| 0 | 1 | 933120: 1 |
| 1 | 8 | 108: 8 |
| 2 | 48 | 2: 48 |
| 3 | 24 | 1: 18, 3: 3, 4: 3 |
| 4 | 24 | 1: 21, 2: 1, 72: 2 |
| 5 | 24 | 1: 23, 3: 1 |

Depths 3–5 use a seeded sample without replacement, not exhaustive
enumeration. Thus the large one-turn intersection does not justify
assuming comparable savings for longer middle runs. This does not
bound overlaps between different middles or establish coverage.
The native enumeration is a computational check, not a Lean proof.

Run `python3 -B lower/h200/global_checker_conjugate_probe.py` from
the repository root. A C++17 compiler is required. The probe uses
only local CPU and checks identity and one-turn controls.
