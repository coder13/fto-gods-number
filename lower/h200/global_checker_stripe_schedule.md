# Body-major target scheduling

`TargetStripeSchedule.lean` proves the streaming schedule's indexing
contract against `TargetSchedule.index`. A body is the packed edge and
two centre ranks. Its 11,520 corner slots are consecutive. Dividing a slot
by the corner count recovers the body, and taking the remainder recovers
the corner. The worker is the body rank modulo the worker count.

The proof establishes existence and uniqueness of each slot's stripe,
decoding of every bounded raw index, and conditional coverage from
per-stripe certificates. Sparse producer witnesses can be combined by
existence of valid evidence. Repeating sources or adding sources cannot
remove a certificate.

This is a scheduling theorem. It does not establish that any outstanding
slot has a 23-turn solution. The physical legality, canonicalization and
symmetry transport links are in `LegalOrbitSchedule` and
`TargetPhysicalSchedule`. Concrete producer evidence and its provenance
must still be checked separately.

## Physical upper-bound bridge

`LegalStripeUpper.lean` additionally embeds every legal position into a
body-major schedule using the proved factoradic edge rank and legal centre
and corner ranks. It proves slot injectivity and that certifying every
canonical legal position in its assigned stripe implies `upper 23`.

This conservative schedule uses all 479,001,600 factoradic edge ranks.
The native compressed schedule uses 416,888 edge classes. Connecting that
compressed catalogue to the physical theorem still requires a proved
catalogue completeness and rank/transport adapter. The conditional theorem
does not certify the remaining positions.
