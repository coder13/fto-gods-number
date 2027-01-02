# Long heads with short tails on the named slices

Consider all 12 goal frames and alternating nonidentity checkerboard runs,
with each run charged its shortest labelled distance. The head consists of
all but the last run and costs at least 17. The final run costs at most C.
This bound applies to the 24 selected named side palettes, with all other
centers, edges and corners free.

## Counting rule

Project each run onto the 12 sites of the selected side and forget color
names. There are 15,400 partitions into four triples. The 288 paired actions
preserving this side and the two boards partition these into orbits. The
initial unlabelled partition is the same in every goal frame and is fixed
by these actions. Conjugation preserves both boards and each labelled
shortest price. Consequently the orbit-transition matrix, with entries
counted separately at each price, gives exact tuple counts on unlabelled
partitions. The DP retains the head price, alternates boards, and appends
the final run at its exact price.

Suppose `n` is the resulting per-frame tuple mass in the unlabelled orbit
of a particular target palette. The full paired action also relabels colors
and permutes all 12 goal frames. If the target's named-palette orbit has
size `m`, each of its members receives the same number of tuples across all
frames. The unlabelled mass includes every member of this named orbit, and
possibly other colorings. Thus `floor(12*n/m)` is an upper bound for the
target's named tuples. All 24 representatives have `m=288`. The script sums
these bounds separately by exact run count. Each tuple yields at most one
physical state, and duplicates only make the upper bound looser.

The independent shallow audit enumerates full labelled subgroup actions
through total price four and checks the projected mass and named-palette
equivariance. The native distance tables, legal-product census and full
symmetry action remain computational premises. No Lean proof of this DP or
its numeric census is claimed.

## Results and scope

Each named slice has 1,019,744,590,233,600,000 states under the native
legal-product census. At total 21, the following are maximum tuple upper
bounds over the 24 slices for the long-head part alone.

| Route language | Maximum fraction of one named slice |
| --- | --- |
| ≤6 runs, final cost ≤2 | 4.399314% |
| ≤7 runs, final cost ≤1 | 15.491410% |
| ≤6 runs with final cost ≤2, or exactly 7 with final cost ≤1 | 17.698362% |

The hybrid bound adds disjoint run-count buckets, not disjoint sets of
states. If the independently audited all-goal ≤16-head plus one-run bound
leaves at least 19.161846% of each slice, the union with the hybrid route
still leaves at least 1.4634% of each slice. A route whose head price is
≤16 is already in that earlier language. This does not exclude longer
interleavings, larger tails, or other solutions within 21 or 23 turns.
At total 23 the hybrid bound exceeds the slice population and is
inconclusive.

Reproduce from `lower/h200` with

```sh
python3 -B global_checker_long_head_projection.py
python3 -B global_checker_long_head_projection_audit.py
```
