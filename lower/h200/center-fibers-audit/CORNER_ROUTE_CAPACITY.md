# Capacity of routes through a solved body

The corner-correction bank gives a valid solution after the edges and centers
have been aligned. This experiment bounds the larger class that allows **any**
corner correction after such an alignment. It considers all 12 solved frames
and the 24 named center slices in the frozen selected-slice manifest.

For a named slice with center value `z`, let (N_j(z)) count pairs of a
solved frame and a locally normalized length-`j` face-turn word whose
selected center projection is (z). Let `C(t)` be an upper bound on the
number of corner rows that can be solved in `t` moves from a fixed solved
body, allowing any goal frame. The number of distinct positions in the slice
with a solution that passes through a solved body after at most `k` moves
and finishes in at most 23 is bounded by

$$
\sum_{j=0}^k N_j(z) C(23-j).
$$

A route can be reversed from its intermediate solved body. Its prefix can be
normalized by combining consecutive turns of one face and sorting adjacent
commuting turns. These operations preserve the full permutation and never
increase length. The reverse prefix is counted among the words in `N_j`.
For every such word, there are at most `C(23-j)` choices of the intermediate
corner row. This counts collisions repeatedly and therefore gives an upper
bound. The paired symmetries preserve the move alphabet, goal set, and route
class, so their images are included.

The corner-only projection supplies `C(t)` for larger budgets. For budgets
at most 10, a 5+5 meet-in-the-middle enumeration matches the bodies of two
half words, one from the solved body and one from any goal. Pulling the goal
corners back through the first half gives every correctable corner row.
The 17 resulting rows have explicit witnesses replayed in the native and
independent geometric models. There is one row through budget 8 and 17
through budgets 9 and 10. Symmetry transports this count to every solved
frame, with closure of the corner projection checked in the script.

## Results

Each named slice has 1,019,744,590,233,600,000 legal states under the project's
product count. The bounds below are fractions of that population, not
measured coverage.

| Maximum moves before the solved body | Smallest upper bound | Largest upper bound |
| ---: | ---: | ---: |
| 18 | 0.4289% | 0.4588% |
| 19 | 5.5679% | 5.8143% |
| 20 | 72.2964% | 74.3996% |
| 21 | 937.5789% | 955.6828% |

Thus this route class cannot cover any entire named slice with a solved-body
entrance by move 20. At move 21 the bound exceeds the population and gives no
coverage guarantee. This does not rule out routes that keep the body partly
unsolved longer, including mixed-piece solutions.

The result uses the project's native move model, selected-slice manifest,
and legal-state product count. The counting code is computational evidence,
with direct checks of word layers 0–2 and replayed correction witnesses. It
has not been formalized in Lean.

## Reproduction

From `lower/h200`, run

```sh
python3 -B center-fibers-audit/corner_route_palette_capacity.py > /tmp/corner-route-palette-capacity.json
```

Compare the output with `center-fibers-audit/corner-route-palette-capacity.json`.
A C++17 compiler is required. The script builds its counter in a temporary
directory. The JSON includes all per-slice integer bounds and correction words.
