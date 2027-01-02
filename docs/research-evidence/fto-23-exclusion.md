# Two regular FTO positions at distance 23

**Both scrambles require exactly 23 turns.** Bespin verified them on 31 December 2026 UTC.

Start solved and read from left to right. Each token is one face turn of 120°. A prime means counterclockwise as viewed from outside the face. BR and BL each name one face. Whole-puzzle rotations are free, and centres of the same colour are interchangeable.

### Scramble A

```text
BL' B U R U BL BR L BL L B R' U B D BL L U' F D' L BL U
```

The inverse solves it in 23 turns.

```text
U' BL' L' D F' U L' BL' D' B' U' R B' L' BL' L' BR' BL' U' R' U' B' BL
```

### Scramble B

```text
BR' BL B L D' L' BL BR' D B L U B' L BL' D' B' BL' BR U BL U BL
```

The inverse solves it in 23 turns.

```text
BL' U' BL' U' BR' BL B D BL L' B U' L' B' D' BR BL' L D L' B' BL' BR
```

## Why fewer moves cannot work

Both sequences and their inverses were checked geometrically on 72 stickers and in the 60-site model. Lean checks that the resulting positions are legal and lie in different symmetry orbits.

Both positions can be oriented to have the same edges and centres. The search tracks every way to solve those parts in at most 22 turns, using symmetry and pruning to skip equivalent or impossible paths. Reversing each successful path from solved identifies the exact starting arrangement of the corners it solves. A shorter solution for either scramble would therefore show up among those arrangements or their symmetries.

Of 11,520 possible corner arrangements, 11,516 have verified solutions in 22 turns or fewer. The remaining four are A and the three symmetry variants of B. All four have verified 23-turn solutions. The search records call these arrangements “rows”.

Bespin reached the same result in two ways.

- The fresh RTX 3050 run matched all 1,536 archived partitions. The GPU spent 52 minutes 28 seconds searching, excluding the interruption between runs.
- A separate implementation on the Ryzen 7 3700X used a different move order, prefix selection and lookup table. In 1 hour 40 minutes 59 seconds it checked all 121,320 starting branches and reproduced all 11,636 distinct normalized paths from the GPU records. The same four rows had no solution in 22 turns or fewer.

## What was verified

This is a computer-assisted proof. Lean checks the 23-turn solutions, the separation of the two symmetry classes and the exclusion of the four positions from the recorded hits. Its lower-bound theorem assumes that the filters and search workers covered every required path. The native code and run audits supply that evidence. The computation establishes distances for these positions and leaves the overall diameter open.

## Recheck the result

Extract `FTO-23-proof.zip`, enter the `FTO-23` folder and run `python3 -B verify.py` with Python 3.10 or later. This checks the saved records and replays the solutions without a GPU. See `argument.md` for the proof and `README.md` for how to rerun the search and build the Lean proofs.
