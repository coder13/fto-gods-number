# Free-body certificate 0198465b32a7

The coordinator's frozen ledger contains one solving scramble for each of
the 11,520 sorted corner assignments at the given 36-site body. The ledger
and accompanying Lean source were supplied by the coordination task. The
uncompressed ledger digest and proof digest are recorded in `audit.json`.

From the repository root, reproduce the native and independent model replays
and the named-inventory intersection with
`python3 -B lower/h200/global_checker_free_body_audit.py`.
From `lean/`, run
`lake env lean Fto/Lower/FreeBody0198465b32a7.lean`.

The Lean theorem gives a within-23 bound for legal states whose body agrees
with a symmetry image of the base. It uses the existing `GlobalRadius`
transfer theorem. The native audit finds 576 distinct body images and no
matches in the five named completed-body files it checks. The 6,635,520
framed positions correspond to 552,960 rotation classes if the rotation
action is free. This is an upper count for incremental historical coverage
until all partial inventories and other sources have been reconciled.
It does not prove the global bound or certify the census partition.
