# Centre checkpoint capacity

Let Q(d) be the set of corner and edge site actions of routes of at
most d turns, followed by a free rotation that restores solved
centre colours. Rotations conjugate face turns to face turns.

A route can be split into two normalized halves q and p, with
h = q p^-1 r for a rotation r. The necessary and sufficient centre
condition is that solved.q and solved.r^-1.p have identical centre
colours. Normalizing each half preserves its action and cannot
increase length.

The 6+6 enumeration gives |Q(11)| = 5,601 and |Q(12)| = 35,437.
The independent direct enumeration through depth 8 matches 185
actions and both fingerprints. The 5+6 and 6+5 joins both reproduce
Q(11). The full counts are computational.

If a route between solved and a centre-solved target has a centre
solved waypoint with segment lengths at most 11 and 12, rotate
the waypoint to standard centre colours and conjugate subsequent
turns. Each segment then induces an element of Q(11) or Q(12).
Their products yield at most 198,482,637 distinct corner and edge
actions. The centre-site kernel gives at least 2,759,049,216,000
distinct centre-solved coloured states, as established by
global_checker_center_return.py. Thus some centre-solved states
have no such checkpoint route. Even allowing 12 turns on each side
gives at most 1,255,780,969 products, below the same lower bound.
General routes of length 23 need
not visit solved centres at such a checkpoint.

Run python3 -B lower/h200/global_checker_checkpoint.py from the
repository root. The Lean file CheckpointCapacity.lean proves the
abstract finite inventory bound. The concrete action census and
its linkage to the puzzle remain computational.

An explicit legal state outside the 11+12, 12+11 and 12+12 products
is recorded in results/family-wave/center-checkpoint-witness.json.
The witness includes a straight-line reachability certificate over the
native face generators. Generate it with global_checker_checkpoint_witness.py
and its --output option. Generation also writes the sorted action
inventories to /private/tmp/fto-center-checkpoint-inventories.
Use --verify-inventory with that directory and the same --output path
to check the certificate and the exclusion against the hashed inventories.
This state has no certified unrestricted distance of 24.
