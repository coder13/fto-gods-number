# Packed physical replay pilot

Four receipts from the frozen join205 delta are replayed in parallel using
`Fto.Sliced`. The generated theorems identify each lane with its complete
60-site state and establish the 23-turn bound. This tests the packed
interface, including the actual frame and move encoding. It does not certify
the other 67 delta receipts or the full row.

From the repository root run
`python3 upper/construct23/packed_pilot.py upper/construct23/join205-verified/fresh.json /private/tmp/fto-packed4.lean`,
then from `lean/` run
`lake env lean -j1 ../upper/construct23/packed-pilot/Packed4.lean`.
The local Lean 4.37.1 check passed. Scaling packed replay to a full body
requires a separate resource budget and an exact lane-to-corner coverage
proof.
