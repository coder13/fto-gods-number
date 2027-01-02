# Restricted square search for the solved-body six-corner twist

All results here are **inconclusive** for minimum distance. Only a positive
word, independently replayed, could provide evidence. No match was found.

Run from lower/h200 on ARM64 with NEON and a C++17 compiler.

```sh
python3 -B twist_alt_square.py
python3 -B twist_alt_square.py --extra
```

The first command runs the two odd-edge symmetry classes tested separately
during development (involutions and the order-four extension). The option
`--order4` selects the extension. The second command selects a restricted
23-turn form. The runner compiles into a temporary directory. No external
tables are needed. The separate `twist_alt.py` was an initial inverse-word
test with the ordinary solved frame. It is superseded by the broader
conjugate experiments and is unnecessary for the square test.

## Construction

Products compose site permutations, so a word X followed by a word Y acts
as X Y. Let S be solved, T the twisted starting row, and P a geometric
symmetry preserving solved colours up to recolouring. The model checks that
P² is a goal rotation. Conjugation by P maps each turn to a legal turn.

Write X = A B where A and B are normal words of length five and six.
The 22-turn candidate is X followed by the renamed copy P X P⁻¹. Its site
action is (X P)² P⁻². For each tested P the Python driver enumerates all
11,520 corner permutations with native witnesses and keeps those X whose
square (X P)² sends T's corners to a goal frame G. For each A and allowed
corner permutation C, the C++ join indexes B by the corners of A⁻¹ C.
Checking the square of P A B on edge sites against P G P⁻¹ then tests all
edges. Surviving words are replayed against all 60 native entries. The main
square sample fixes the first turn of A to zero.

The extension tests T (X P)² = S M where M is turn zero. Append the
single renamed inverse P² M⁻¹ P⁻² to obtain the frame S P⁻². On edges,
Y = X P must satisfy Y² = M. Thus Y commutes with M and preserves the
unique three-cycle (25,27,35). Its restriction to that cycle must be M⁻¹.
This adds three constraints B[P[i]] = A⁻¹[M⁻¹[i]] to the bucket index.
All first turns are allowed in this test. Only the displayed target S M
is tested, without additional intermediate rotations.

## Local measurements

| Sample | P representatives with roots | Candidate pairs tested after indexing | Passed corner and edge tests | Full hits |
|---|---:|---:|---:|---:|
| 22 turns, odd-edge involutions | 2 | 7,229,367,574 | 3,119,781 | 0 |
| 22 turns, odd-edge order four | 2 | 7,229,865,254 | 1,718,592 | 0 |
| 23 turns, one-turn extension | 4 | 5,723,307 | 32,859 | 0 |

The extension counts include possible bucket collisions. The exact vector
comparison follows the bucket check. These are restricted word families,
with no claim to cover other solutions, other endings, or all symmetries.
