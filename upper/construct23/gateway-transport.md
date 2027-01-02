# Physical gateway transport

`BalancedTransport.fibres` counts weighted routes between key fibres. Lists
count multiplicity. Each route must permute the physical inventory and map
its source fibre exactly onto its destination fibre. Outgoing weight is
constant on sources; incoming weight is constant on certified destinations.
The theorem bounds the number of certified original states without any
assumption about independence or disjoint route images.

`GatewayKey.key_run_iff` proves exact fibre transport under arbitrary move
words. It uses all equality pairs on the twelve invariant sites, so repeated
colours are allowed. `route_keys` reduces alignment to one representative
endpoint per route. `GatewayPhysical.run_perm` uses the inverse word to
show that a move permutes any duplicate-free, move-closed inventory.
`gateway_at` gives the physical costed result. `gateway_sym` additionally
allows a post-word symmetry, subject to inventory permutation, key
reflection and solution pullback. `symmetry_pull` supplies the latter
when an inverse symmetry and its full-state identity are available.
`GatewayKey.palette_key_iff` proves the required key reflection for a
site map preserving the selected sites and a palette permutation. Its
hypotheses explicitly require bounded labels and injectivity on that
palette. `gateway_sym` requires these bounds on the inventory and on the
route representatives, so it does not assume arbitrary natural labels
are permuted.
`GatewayKey.matrix_iff` provides a finite equality-matrix representation of
the physical key. `GatewayPhysical.gateway_matrix` accepts table sums and
endpoint checks stated with these matrices. `symmetry_key` specializes
palette reflection to the project's actual symmetry action.

The two kernel-checked controls in `GatewayControls.lean` use the physical
60-site A state, not an abstract pattern. The arrivals are [2] and [2,5],
with 22- and 21-turn physical finishes respectively. Their endpoint keys
match representatives of the selected patterns 04b.136.289.57a and
049.136.28a.57b. Both finishes reach frame 0.

## Remaining obligations

The native route tables in the group workspace are not imported as Lean
certificates. For a full numerical theorem one must link the native pattern
codec and all weighted rows to the physical keys, verify every endpoint and
the row/column sums, and instantiate a duplicate-free move-closed legal
inventory and the destination solution predicate. For symmetry routes one
must also certify the full-state inverse and its key action on the relevant
palette and verify preservation of that inventory. In particular an
unrestricted relabelling need not preserve the chosen twelve sites.
The representative checks alone do not establish uniform weights.

Native snapshot under `directed-validation/matched/symbolic/gateway/lift`:

| File | SHA-256 |
|---|---|
| route1.tsv | a016cda949437cb51e9a354bf0079c2be003b7fa1a3104759223ab192124515d |
| route2.tsv | d8204fa59ee0e3125c7fa5ea687e1b6cf64a3db940a4d9b7733e1f4ded2256a8 |
| cover1.json | 46d24ea30d6528d71de929e6b8dc92e09a9c93cc3d19bead276194d029660f79 |
| cover2.json | 38d4b50f87d51c914f8fd0379c2fb12e1a2f51b7b2c79f22670f84befab8db51 |
| model.txt | ffe4c398c0dbc84472567a2e234e7bda0fbdb6756242e2fd19312df944ce35be |
| A.tsv | 9686c4b4c41910b1ab8e61b8edd8ebb922695d8db8bc7aa1b989b8fb20ad48be |

Route 1 has native row/column weights 251/2200 on 1,757 selected
patterns; route 2 has 131/7700 on 262. Native verification is
`python3 check.py` in that directory. These are conditional transfer
bounds for 22- and 21-turn destination certificates respectively. They do
not prove that all selected destinations have those certificates. Counts
from the two tables cannot be added without an overlap argument.

To check the Lean files, compile in dependency order with the project's
Lean toolchain and the `upper/construct23` module path. The printed axioms
for these theorems are standard Lean axioms only.
