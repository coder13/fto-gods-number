# Depth-four mixed-route controls

The frozen review-group deep184 and deep185 records are in `deep4-data/`.
The source records give a frame, a forward head, its physical endpoint,
and a normalized destination. A normalized destination is not automatically
reached at the head's cost. The audit reconstructs a B-only normalizer
using the existing distance masks, checks its actual move sequence on all
60 sites, and charges it to the head. The complete replay is also checked
backwards to the original frame.

All 3 wave-184 and 9 wave-185 controls reconstruct within 23. Total costs
are 18 (one), 19 (four), 20 (six), 21 (one). Normalizers cost 7–9.
The 12 full destinations are distinct and have no exact overlap with the
frozen reverse3 solution archive. This does not establish global novelty or
symmetry-disjointness from every other inventory. The source producer
reported zero prior six-A key hits for these controls. The mixed routes
are not credited as six-A arrivals. No whole-block closure follows.

`MixedRoute.checked` supplies the general charged replay theorem.
`Deep4Panel.covered` independently checks all 12 complete physical solutions
in Lean using the packed replay interface.

Reproduce from the repository root.

    python3 -B upper/construct23/audit_deep4_mixed.py > /tmp/deep4-mixed.json
    cmp /tmp/deep4-mixed.json upper/construct23/deep4-mixed.json
    python3 -B upper/construct23/emit_deep4_panel.py

Kernel-check `Deep4Panel.lean` and `MixedRoute.lean` using the project Lake
environment. The audit depends on the existing native model, B bank and
shell-distance data. The source JSON records the frozen input hashes.

## Residual and transfer scope

`ChargedResidual.rankCriterion` combines a sound prior mask, aligned packed
batches and individually priced mixed routes. Its remaining predicate is the
intersection of their complements on the same physical corner catalogue.
Overlapping routes receive no extra credit. Legality is required only for
the joins being proved. All three sources need physical soundness evidence.

The 12 controls certify their exact full destinations. A route may be reused
at another destination only with a new full-state endpoint equality and
charged budget, or a proved transport law with its alignment conditions.
The source's zero six-A key hits remain zero. These controls use deeper
openings and a charged B normalizer, so they belong to the mixed-route bank.
