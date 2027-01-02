# Corner loops and the limit of serial body solving

The independent body census gives
\((12!/2)\binom{12}{3,3,3,3}^2 = 32,716,805,603,328,000,000\)
distinct framed edge/center bodies in the product model. This is an external
count, conditional on the product model and its reachability assumptions.
The Lean result below takes the size and distinctness of the legal body list
as hypotheses.

## Short loops

Run from the repository root with a fresh output directory.

```sh
python3 -B upper/construct23/kernel_loops.py /tmp/fto-kernel5 --depth 5
```

The search enumerates normalized words through depth five and compares
their colored bodies. A collision supplies a loop by following one word
and undoing the other. The retained 16 distinct corner permutations each
have a nine-turn witness. They fix edges pointwise and cycle three center
sites within one face. The loop and its inverse are both included where
found. The supplied loop file and result are the outputs of this search.

The generated corner-site permutation group has 11,520 elements. Dijkstra
using just these loops and their actual nine-turn costs reaches all 11,520
corner configurations in the native model. The distance histogram is

| Turns | Corners |
|---:|---:|
| 0 | 1 |
| 9 | 16 |
| 18 | 208 |
| 27 | 1,764 |
| 36 | 6,439 |
| 45 | 2,957 |
| 54 | 135 |

These are distances in the discovered loop system, not optimal FTO
distances. Only 225 configurations have a witness of at most 23 turns
using these loops alone. The search does not show that the other corners
lack short full-puzzle solutions.

[CornerLoops.lean](../CornerLoops.lean) proves the site action of each
loop and preservation of the body when its particular face has three
equal center colors. It also proves preservation for any chain of loops
whose affected faces initially satisfy that condition. It does not
formalize the 11,520-element group census or its distance histogram.

## Serial capacity

[SerialCapacity.lean](../SerialCapacity.lean) proves that any move word
has an action-equivalent, no-longer representative with no consecutive
turns of the same face. It constructs an enumeration containing every
such word and proves its length. For at most 16 turns the enumeration
has 2,680,557,954,226,918,321 entries. Even allowing all 12 goal frames,
the capacity is 32,166,695,450,723,019,852, below the external body count
by 550,110,152,604,980,148.

The Lean theorem `no_serial_body_cover` makes the assumption precise.
Given a duplicate-free list of legal body projections of the stated
size, no choice of at most 16 turns from the 12 frames can cover it.
The theorem does not establish the cardinality or reachability
assumptions. The word enumeration allows duplicates, so this is an
upper bound on distinct projected outcomes.

A universal scheme with a fixed body-first budget of 14 turns and a
separate nine-turn corner correction therefore cannot establish 23
under that count. More general methods can interleave work or choose
different body paths based on the corners. The obstruction leaves those
methods open.

Check both Lean files with the project toolchain from the `lean`
directory.

```sh
lake env lean -j1 ../upper/construct23/CornerLoops.lean
lake env lean -j1 ../upper/construct23/SerialCapacity.lean
```

## Edge-first capacity

A separate obstruction is stronger for a strictly edge-first schedule.
For a fixed edge frame, a suffix of at most 13 turns cannot solve every
state in that fiber under the product-model count
\(11520 \cdot 369600^2 = 1,573,679,923,200,000\).

The Lean proof splits every normalized 13-turn word after at most 11
turns. Among the 241 reduced words of length at most two, each distinct
edge action occurs at most twice. For a fixed prefix and goal frame,
edge injectivity forces all successful suffixes to have the same edge
action. Thus at most \(12 \cdot 2 \cdot \operatorname{capacity}(11)
=119,617,925,011,608\) full states in the chosen edge fiber can be
reached from goal frames. The proof establishes this bound with
`aligned_length`, `aligned_complete` and `no_edge_finish`.
The size of the legal fiber is still an external hypothesis.

Run `python3 -B upper/construct23/edge_capacity.py` to reproduce the
independent edge census. Its alternative 8+5 split gives the smaller
external bound 9,089,044,228,044, while the 11+2 split is the one
kernel-checked in Lean.

This rules out a 10/13 schedule that first chooses its edge-fixing
prefix solely from the edge coordinate and then uses at most 13 turns
to finish every remaining coordinate. On a fixed edge fiber the
first choice is constant and is invertible. It does not rule out
interleaved methods or a first phase selected using centers and corners.

## Corner simulation

Each nine-turn loop has exactly the same labelled corner-site action as
one ordinary face turn. The correspondence is a bijection on the 16
moves. Lean proves `simulate_corner`, `simulate_length` and
`simulate_body`. Any corner move sequence can therefore be simulated
at nine times its length while preserving the body if the affected
center triples are initially monochromatic. This is a conditional
construction and does not yield a 23-turn global bound.
