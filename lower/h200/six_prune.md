# Whole-axis meeting for 31 and 32

Run `python3 -B six_prune.py` from lower/h200. The two small checks
are independent. The Python test reconstructs all 2,913 raw endpoints
within three moves from a scrambled row translated by each actual
target and compares them with exhaustive turns. The C++ test enumerates
the projected tasks and checks every required source incidence.
Neither check searches shell 10.

## Split

Assume earlier lengths below 2d have been checked and keep only the
exact shell d. For each endpoint x of the shell and each of four axes
A = {a,b} of opposite faces, use x and x m for each of the twelve turns
outside A. Their extension costs are 0 and 1. On the other side apply
the target translation. Align two extensions modulo the nine phases
a^i b^j for i,j in Z/3. Require equality of the aligned full rows.
Accept when both extension costs plus the Hamming distance of the two
phase pairs are at most three. Thus any two phases fit if one endpoint
is direct. Two extended endpoints must share a phase row or column.
A hash table can store nine allowed bits per key by OR-ing the row and
column of each extended insertion, or all nine bits on a direct insertion.
A direct probe needs only key presence.

Every shortest path of length 2d through 2d+3 has exact shell-d
endpoints when d turns are removed at either end. An empty middle or
one turn fits directly. Two turns on one axis fit directly, and two on
distinct axes fit as two extensions on a third axis. For three turns
choose the middle turn's axis. Adjacent turns on this axis commute,
and three on the axis would reduce to at most two. The central run
therefore has length one or two, with at most one off-axis extension
on either side. Conversely a match gives a path because any change of
one phase coordinate costs one turn. For d=10 this covers 20 to 23.
This argument uses the distance equality in six_supergroup.md.

## Alignment and task count

Partition pairs (edge class, axis) by edge stabilizers, shifts along
the chosen axis, and the target involution. Each symmetry transports
both opposite faces together. Each component needs just one root edge
and axis. A symmetry preserves Hamming distance of phases, and shifting
the origin translates both phases together. Applying the target
involution exchanges the two sides and is valid because both use the
same shell and the translation squares into J. The second target
induces the same edge action, changing only the corner payload.

From each root enumerate both sides, all nine phases, then either
identity or one off-axis move. Canonicalize the resulting parent edge
and enumerate **all** its stabilizer actions. Invert each composite
map on the corresponding shell-d payload bucket, returning to the
common root coordinates. This covers every alignment because at a
given raw source edge all its maps to the canonical edge differ by
exactly that stabilizer. Intermediate canonicalizations transport the
remaining move labels, as in six_prune.cpp. Do not independently
minimize the two payloads over ties after alignment. For 32 apply
the additional corner flip on one side only. Any hit needs actual
path recovery and replay.

The graph gives 11,846 tasks, with at most 480 bucket visits per task.
The 2,735,200 distinct (canonical source edge, extension, axis) triples
are all present among 2,807,544 visits, including 217,384 direct.
That is 53.3754 bucket visits per edge class on an unweighted average.
Actual work depends on shell populations. For comparison, streaming
every one- and two-turn extension uses 16+256=272 before loop or tie
costs and includes length 24. A normalized two-turn extension scan
would use 16+208=224. The smaller number of visits here is specific
to checking through 23. A full performance comparison would require
a fused inverse shuffle and measuring the larger hash tables. This
prototype tests the raw phase rule and graph incidence coverage,
not a packed production implementation of the inverse shuffle.
