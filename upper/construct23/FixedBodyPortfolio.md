# Fixed-body, multi-exit certificates

`FixedBodyPortfolio.Panel` links indexed physical corner joins to
other physical bodies through actual exit words, paired symmetries
and explicit corner-rank maps. Each valid alignment is an equality
of full 60-site states. The destination's `known` predicate is
sound at the requested residual budget. `hit` charges the exit
before testing that predicate.

`panel_criterion` proves that it suffices to repair exactly the
legal indexed joins missing from every affordable transported
mask. It also proves the reverse implication for the chosen
bodies. This uses the physical corner-index completeness theorem,
and does not assume all indexed joins are legal or that transports
are free. A missing bit does not establish a distance lower bound.

`rankKnown_sound` connects the existing `FixedBodyCriterion`
prior masks and sparse `RankBatch` receipts to this interface.
The prior mask needs its own soundness proof. The batch carries
its checked word and physical alignment. `upper_of_panel` also
requires physical representation of every legal state by the
selected bodies and direct solutions for all remaining holes.

Build after `FixedBodyCriterion` and `PhysicalPortfolio` and
their dependencies, serially

    lean -j1 -o "$OUT/FixedBodyPortfolio.olean" upper/construct23/FixedBodyPortfolio.lean

The reported theorems use standard axioms only. No new native
mask or whole-slice result is implied by this interface.
