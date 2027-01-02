# Capacity cuts for overlapping owner inventories

For a fixed legal sector with m owners on each side and g targets per
owner, let e_ij count targets owned by both A owner i and B owner j.
Suppose a_i and b_j are upper bounds on the number of targets supplied
by each owner. A target can be credited by either of its owners. For any
sets I,J, at least max(0, sum_{i in I,j in J} e_ij - sum_I a_i -
sum_J b_j) targets are missing. This bound uses actual incidence, so it
does not require the spectral norm assumption.

The maximum over all cuts is the exact minimum number of uncovered targets
in the *relaxation* where each owner may choose any targets in its slice
up to its capacity. To see this, make a flow network with one unit per
target, arcs to its two owners, and owner-to-sink capacities. Integral
max flow assigns targets to owners. A minimum cut can be represented by
two subsets of owners on the sink side, with every target whose two
owners are on that side also on the sink side. Its deficit is the
expression above. Real producers cannot freely choose targets, so a zero
deficit does not establish coverage.

The implementation computes this maximum without materializing zero-capacity
owners or targets. For active owner counts k,l, active incidence row sums
r_i and column sums c_j, and active total E, the all-zero-owner block
has size mg-kg-lg+E. For active inclusion bits x_i,y_j, the objective is
that constant plus sum_i (g-r_i-a_i)x_i + sum_j(g-c_j-b_j)y_j
+ sum_ij e_ij x_i y_j. Replacing xy by x - x(1-y) gives a directed
cut problem with signed unary weights and arcs i→j of capacity e_ij.
The returned cut is independently re-evaluated arithmetically.

The generic cut inequality and existence of an uncovered target when
the capacity is insufficient are checked in Lean in
`Fto.Lower.OwnerCapacityCut`. The flow implementation and physical
incidence extraction are native computations. The min-flow equivalence
and its connection to the complete physical inventory are not Lean proofs.

Reproduce with

```sh
python3 -B lower/h200/global_checker_owner_flow.py
python3 -B lower/h200/global_checker_owner_flow_pilot.py
(cd lean && lake build Fto.Lower.OwnerCapacityCut)
```

The pilot checks 1,000 exhaustive small regular-incidence controls and
a real 640×640 sector's 11,520 corner transports. With two planted
full-owner capacities, the overlap is 18, so the exact cut raises the
hole bound by 18 over simply subtracting the two capacities. The planted
capacities are not solution receipts. This demonstrates the cut, not new
coverage or a global lower bound on puzzle distance. Constructing
incidence for a large active inventory remains a separate cost.
