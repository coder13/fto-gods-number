# B04 target-conditioned alignment gate through twelve

For the frozen B04/04 body (edge sites and all 24 center sites), the
6+6 join finds **zero** alignments of length at most 12 to any of the
12 goal frames. The exact union of routes using a nonempty pinned corner-only
correction at total cost 21 is therefore empty in this 11,520-corner fiber.
Direct solutions through 12 are also absent.
The bank has one zero-cost entry and its cheapest nonidentity entry
costs 9. A nonidentity correction would require an alignment of cost
at most 12, which the join rules out. The zero-cost entry only supplies
direct solutions of length at most 12, which the join also rules out.

This does not rule out direct solutions of length 13–21. The input has
a dual-replayed 21-turn solution. Nor does it rule out other kinds of
correction. At budget 23 the body alignment lower bound of 13 leaves
at most 10 for the bank. Its entries through cost 10 number 17, so a
full-fiber union would require at least 678 distinct goal/alignment
choices, even before overlap. At 21 every covered corner needs its
own direct alignment. No such full-fiber supply is established.

## Evidence

The native join stores all normalized words through six from the
target, queries the twelve goals through six, and uses exact 120-bit
body keys. It retains half words, not just body representatives, so
corner actions are not discarded. The generic completeness theorem is
in `BodyCornerMeet.lean`. The packed transition is checked on every
input bit and move. At depth five the packed join agrees with the
independent byte-key join on the target and a planted positive.
A planted twelve-turn body transport is recovered in the 6+6 run.
The large native computation and physical encoding remain computational
evidence.

The body stabilizer among the 576 paired symmetries has order one.
Consequently the 11,520 corners are singleton orbits within this body,
and the known solution has one image in this fiber. Symmetries moving
the body do not fill this literal fiber. All move and goal transports
were checked in the native model.

The generic list union and cost gates are kernel checked in
`BodyCornerPriceGate.lean`. The numeric bank histogram, physical
correspondence and join results remain native premises.

Run from the repository root

    python3 -B lower/h200/global_checker_body_corner_12.py

The recorded run took 7.48 seconds including compilation and controls.
The fixed-size index holds 6,295,329 words. It uses a 64 MiB slot array
and a roughly 144 MiB row allocation. No GPU or paid compute was used.
The result and input hashes are in
`lower/h200/results/global-checker-body-corner-12.json`.
Stop widening this bank on this body. A useful next certificate needs
a different source of direct long paths or a different charged
correction family with substantial reach.
