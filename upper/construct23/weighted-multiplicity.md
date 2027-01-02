# Integer multiplicity bound

For each distinct representative, let (d) count the priced offers that
cover it and (w) be its orbit size. Gross mass is `gross`, covered mass is
`covered`, and `pairMass` sums weighted unordered pair intersections.
The Lean recurrence `pairs` adds the number of previous hits when a new
offer hits. `pairMass_eq` proves twice this mass equals the weighted sum
of (d(d-1)).

For every natural (k), `offer_certificate` gives
`2*k*g ≤ 2*p + k*(k+1)*u` when (g) bounds gross mass below, (p) bounds
pair mass above, and (u) bounds covered mass above. Thus a positive
(k) gives a lower bound on covered mass by rearrangement and rounding up.
The pointwise inequality uses consecutive integer factors. This handles
nonuniform orbit sizes without assuming free symmetry actions.

The theorem counts the supplied representative list. Establishing that
it is duplicate-free and that its weights and hit predicates describe
the intended physical region remains the producer's obligation. This
lemma supplies no new numerical census. Checked with Lean 4.37.1 on one
thread.
