# Eight-run price-profile edge join

This is an exact fixed-frame test of one narrow sublanguage. Start on A,
alternate eight runs, and require the minimum labelled price of each edge
trit to be (3,2,3,2,3,2,3,3). The minimum is over all 11,520 core choices.
The sum is 21. At total budget 21 every full run must attain its
trit's minimum price, so the head costs 18 and the last run costs 3.

The edge meet-in-the-middle enumerates four trits on each side, joining
their labelled permutations to the target edge permutation. Each matched
trit tuple is passed to the exact center/core/corner join. Full states
are deduplicated by their corner key for the fixed body. The script
retains the least-price witness per corner and dual-replays every hit.
The native legal-product census is the premise for the 11,520-corner
fiber. A 256-tuple independent enumeration checks the edge join on a
small instance, and a planted physical route checks reconstruction.

Run python3 -B global_checker_profile_edge_join.py --full-one from
lower/h200. The full-one mode has a 30-second aggregate time cap and
a 1,000,000-node cap, plus 20,000 per schedule. A result is exhaustive
only if its complete field is true. Without the flag the script
runs a small positive/negative preflight.

The B04 body at frame 1 has 2,204 edge-compatible trit schedules in
this profile. All were tested without censoring. There were nine
one-side center rows, zero full products and zero covered corners
out of 11,520. This does not contradict the separate 21-turn witness
for B04. It excludes only this trit-minimum profile at this frame.
The planted control has a dual-replayed 21-turn witness. Other
profiles, starts, frames and longer languages remain open.
