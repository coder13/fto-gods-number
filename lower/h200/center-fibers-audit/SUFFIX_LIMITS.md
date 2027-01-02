# Limits of single-piece-class finishing stages

Consider a solution of at most 23 face turns with a final stage that
changes only corners, restoring all edges and centers to the solved
frame, or a final stage that changes only edges, restoring all corners
and centers. Intermediate positions may disturb any piece. The prefix
may be an arbitrary word.

These two architectures cannot cover most positions even if the prefix
and final stage are chosen optimally. The bounds below count possible
starting states with at least one such solution. They do not bound
solutions whose final stages mix piece classes.

## Counting argument

For a solved frame, let `T(n)` be the number of trace-normal words of
length at most `n`. Every word has an equivalent trace-normal word of
no greater length. Partition the faces into opposite pairs. Within a
run on one pair the two faces commute, and successive turns of the
same face combine modulo three. Remove empty runs and sort the turns
in each remaining run. The checked move table gives the grammar used
by the counting scripts.

Suppose a corner-only suffix leaves a particular corner configuration
`c` to correct. If its shortest possible correction costs `d(c)`,
there are at most `T(23-d(c))` possible starting states for that
configuration. The solved frame with corner configuration `c` fixes
the full visible state at the stage boundary. Inverting the prefix
determines the starting state. The same argument works for edges.
Different prefixes or different boundary configurations can yield the
same starting state, so these are upper bounds.

The corner join exhausts all words through 14 turns using 6+6, 6+1+6,
and 6+2+6 projected matches. The edge join exhausts all words through
12 using 6+6. Split a trace-normal word into two halves of at most six
turns and the required middle turns. For the right half, store its
inverse as a trace-normal word of no greater length. Match the edge
and center projections for the corner join, or the corner and center
projections for the edge join. The scripts replay every saved word.
The native enumerations establish the cutoff inventories, and the
remaining configurations cost at least 15 and 13 respectively.

The corner bound uses 16 states at cost 9, 96 at 11, 348 at 12,
354 at 13 and 1,071 at 14. The other 9,634 nonidentity corner
configurations cost at least 15. The edge bound uses 40 at cost 8,
72 at 9, 36 at 10, 12 at 11 and 1,464 at 12. The remaining
239,499,175 nonidentity even edge permutations cost at least 13.

For each cutoff inventory, sum the multiplicity times `T(23-d)`.
For the remaining configurations, use `T(8)` for corners and
`T(10)` for edges. Exclude the identity boundary configuration,
which supplies no nontrivial finishing stage. Multiply by the 12
solved frames. The legal population used here is
`11520 * 239500800 * 369600^2`.

## Results

The corner-only upper bound is 987,645,159,736,399,476 starting
states across all frames, about 0.000262% of the legal population.
The edge-only upper bound is 540,363,774,535,224,615,540, about
0.143372%. The union is at most about 0.143634% by addition.
This rules out these finishing stages as the primary source of global
coverage. It does not rule out mixed-piece algorithms or imply that
any position requires more than 23 moves.

Run the following from `lower/h200` to check the inventories and
recompute the arithmetic.

```sh
python3 -B center-fibers-audit/corner_suffix_capacity.py
python3 -B center-fibers-audit/edge_suffix_capacity.py
```

Add `--recount` to rerun the exhaustive native joins. These counts
depend on the native projection enumeration and the project's legal
product census. They have not been proved in Lean. The saved JSON
files give the exact integer bounds and inventory hashes.
