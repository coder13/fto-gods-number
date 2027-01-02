# B04: the first priced corner-correction boundary

For the frozen B04/04 body, the native 6+1+6 join found no alignment
of its 36 edge/center readings with any of the 12 goal frames through
13 turns. This is a body-projection exclusion for one literal body.
Its 11,520 corner choices remain a separate fiber.

The pinned corner-only bank has one identity and 16 nonidentity
entries at its minimum recorded cost of 9. A route consisting of a
body alignment followed by a nonempty bank entry therefore costs at
least 14 + 9. No such route fits 21 or 22. At 23 it must use a
14-turn alignment and a 9-turn entry. Each goal/alignment can yield
at most 16 distinct starting corners via nonempty entries, so covering
the fiber by those entries alone needs at least 720 alignments. Including
the identity gives at most 17 per alignment and the weaker floor 678.
Neither floor proves that these alignments exist or cover the fiber.

## Join and controls

The search takes normalized target-side words through six, an optional
middle turn, and normalized goal-side words through six in reverse.
For any path of length at most 13, split at the middle and normalize
the two halves on their respective physical states. Their endpoints
are preserved. The original middle turn, if present, remains available.
The body projection is compared on all 36 sites.

A Bloom filter only rejects keys not inserted in the goal traversal.
Candidates passing it are checked against the exact packed 120-bit
key in a second traversal. The program aborts on its candidate or
match limit; an aborted run is not an exclusion. The packed transition
was checked on every input bit and move. The shallow 1+1+1 join
agreed with independent Cartesian enumeration of full corner/goal
keys. The planted 13-turn word was recovered. The 58,606 match records
are for that planted control, not B04.

The run took 21.113 seconds including compilation, controls and replay
of the known B04 witness. The filter uses 128 MiB. No GPU or paid work
was used. The native result and physical encoding are computational
evidence. BodyCornerBoundary13.lean kernel-checks the conditional
arithmetic, not the native exclusion.

## Stop gate

The tested ≤13-alignment plus bank grammar covers zero of 11,520
corners at both 21 and 23. At 23 the next nonempty-bank boundary is
exactly 14+9. Direct solutions at lengths 14–23 and other correction
families remain open. In particular, the known 21-turn B04 solution
is outside this grammar. No whole-slice or global exclusion follows.
Further bank expansion alone cannot change the ≤22 result unless it
supplies a shorter nonidentity correction.

From the repository root run

    python3 -B lower/h200/global_checker_body_corner_13.py

The result is in results/global-checker-body-corner-13.json.
