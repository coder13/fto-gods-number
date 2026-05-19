# Proof Strategy

## Long-Term Goal

The long-term goal is a theorem of the form:

```text
Every regular FTO state can be solved in at most N face turns.
```

This repository does not prove that yet.

## Scale

Regular FTO has about:

```text
31,408,133,379,194,880,000,000 states
```

Naive enumeration is not viable.

Coordinate scale:

| Coordinate | Approx states | Feasibility |
| --- | ---: | --- |
| Vertex canonical | 960 | trivial |
| Edge even permutation | 239,500,800 | feasible |
| One regular center orbit | 369,600 | feasible |
| Full regular center coordinate | 136,604,160,000 | too large for local VRAM |
| Full regular FTO | about 3.14e22 | impossible to store directly |

## Lower Bounds

Current work proves lower bounds for individual candidates:

```text
prove no solution through depth d
therefore candidate requires at least d + 1 moves
```

This is useful for finding hard positions and validating the optimal verifier,
but it does not prove a global upper bound.

Current best:

```text
case: lower_bound_gpu_beam_3050_20260505_183244_top01_lower21
proved no solution through 20
verified lower bound >= 21
```

## Upper-Bound Proof Direction

A future God's-number proof likely needs a bucket/coset system, similar in
spirit to Cube20:

```text
for each reduced bucket representative:
    prove every state in the bucket solves within N
    save checksum, max depth reached, search parameters, and result metadata
```

Likely future bucket coordinates include combinations of:

```text
edge coordinate
center projection
vertex coordinate
symmetry class
inverse symmetry
regular-center canonical form
```

The proof does not need optimal solutions for every state. It needs to prove
that no state escapes the proposed upper bound.

## References

- Cube20 proof background: https://www.cube20.org/
- Jaap's FTO page: https://www.jaapsch.net/puzzles/octaface.htm
- Public hard-position discussion: https://www.speedsolving.com/threads/some-hard-positions-for-face-turning-octahedron-puzzle.95216/

## Milestones

Completed or partly completed:

```text
Milestone 1: full FTO state model works
Milestone 2: edge coordinate has 239,500,800 states
Milestone 3: edge PDB generation and saving
Milestone 4: IDA* solves shallow random FTO states optimally
Milestone 4b: proof/candidate artifact pipeline exists
Milestone 6: initial center PDBs and center-pair PDBs
```

Next major milestones:

```text
Milestone 5: verify a known 21-move edge-only hard state
Milestone 7: verify a known 23-move regular FTO state
Milestone 8: search for 24-move regular FTO states
Milestone 9: design and implement coset/bucket proof for a global upper bound
```
