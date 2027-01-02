# Capacity of a single-checkerboard finish

The restricted scheme starts at solved, applies turns of one checkerboard,
then at most d arbitrary turns. Reverse the scramble for solving. The
unrestricted portion can be before or after the checkerboard when viewed
in the opposite direction. This section bounds this scheme only.

Let H be the labelled subgroup of one checkerboard, of order 933,120.
The two sides are conjugate. A word ending in a suffix whose action is
equivalent modulo right multiplication by H can replace that suffix
without changing the left coset pH. Left multiplication by the earlier
part of the word preserves coset equality.

## Shortlex coset bound

`checker_coset_automaton.py` verifies labelled rewrite identities and
uses `checker_coset_rules.cpp` to enumerate normal words through length
six, in face-then-direction shortlex order. If a word's pH was already
seen, that word is a forbidden terminal pattern. Labelled identities
are forbidden anywhere. The automaton counts accepted words through
depth 15. Every shortest lexicographically first coset representative
avoids these patterns, so the counts are upper bounds. The first seven
layers agree with an independent exact coset BFS.

At d=14 the resulting upper bound, even allowing an unlimited H finish,
is **13.0184%** of the rotation-normalized census, summed over both
sides. At d=15 the bound is **168.0326%**, which cannot reject that
architecture. These are upper bounds and include duplicate coloured
positions and overlap between sides. No coverage is credited.

## Total-length bound

`checker_weighted_capacity.py` also checks the exact H distance
histogram. For a 23-turn limit, move any initial H turns of the
unrestricted portion into the H part. The remaining arbitrary word
starts on the opposite side, or is empty. Count its shortlex-compatible
words and multiply by the H ball at the remaining budget. Sum over
lengths and both sides. At d=15 the result is **159.9871%**, still
inconclusive. At d=14 it is weaker than the coset bound.

The separate `checker_coset_frontier.py` enumerates exact coset shells
through depth six by left multiplication. It records all possible
inward faces and bounds extensions using shortlex boundary restrictions.
This gives a second d=14 bound of **13.1626%** and verifies the shallow
counts independently of the automaton's word enumeration. Its cap
discards any incomplete layer.

The population used is 31,408,133,379,194,880,000,000 positions modulo
rotations. These are native calculations with checked move identities
and subgroup factors. The full census and these numerical bounds have
not been linked to a kernel-checked global diameter theorem. They do not
exclude mixed-checkerboard finishes, other phase structures, or a
larger unrestricted portion.

## Reproduce

Run from the repository root with fresh output paths.

```sh
P=lower/h200/repeated_edge
python3 -B "$P/checker_coset_frontier.py" /tmp/frontier.json --depth 6 --cap 3200000
python3 -B "$P/checker_coset_automaton.py" /tmp/cosets.json --terminal-depth 6
python3 -B "$P/checker_weighted_capacity.py" /tmp/weighted.json
```

The depth-six BFS and automaton each use a few million native entries.
Saved results are in `lower/h200/results/family-wave/checker-capacity-v8/`.

## One opposite-side interruption

`checker_interrupt_capacity.py` extends the capacity test to a checkerboard
route with at most one opposite-side turn, followed by at most d arbitrary
turns. The total budget is 23. Let S(n) bound the number of coloured endpoints
of H* A? H* in n turns. The archived native key/phase enumeration supplies
bounds through n=11. The first five layers are checked again by direct
coloured multiplication. For larger n, two independent upper bounds are
available. A last H turn gives at most 8 S(n-1) possibilities, and a last
opposite turn gives at most 8 |H|. Alternatively, count labelled products
using the physical H distance histogram, giving
|H<=n| + 8 sum(i+j<=n-1) |H_i| |H_j|. Take the smaller bound.

In the arbitrary portion, fold its initial H turns into the preceding
checkerboard route. The remaining shortest normal scramble is empty or
starts on the opposite side. Multiply its bounded count by S(23-i), sum
over i, and sum over both choices of side. This overcounts intersections.

The resulting upper bounds as fractions of the rotation-normalized
population are 4.5662% at d=8, 19.1320% at d=9, 67.6585% at d=10, and
212.5177% at d=11. Thus this restricted architecture with d<=10 cannot
cover all positions, subject to the native enumeration and census
assumptions. The d=11 bound is inconclusive. These results do not rule out
multiple interruptions or other architectures and add no certified states.

Reproduce with a fresh output path from the repository root.

```sh
python3 -B lower/h200/repeated_edge/checker_interrupt_capacity.py /private/tmp/interrupt-capacity.json
```

Add `--recheck-native` to repeat the expensive coloured enumeration.
The saved result is in `lower/h200/results/family-wave/checker-interrupt-capacity-v9/bounds.json`.
