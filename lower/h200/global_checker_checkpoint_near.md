# Checkpoints near solved centre colours

This experiment extends the solved-centre checkpoint count to a ball of
nearby centre colourings. It considers a fixed solved orientation and
endpoints with solved centre colours. It does not exclude unrestricted
23-turn solutions or establish a distance of 24.

Let Q_d(c) contain the distinct corner and edge site actions of scrambles
of length at most d from the solved orientation to centre colouring c.
For a route to a centre-solved endpoint with a waypoint of colour c,
the two halves can both be viewed as routes from solved centres to c.
If their actions are q and p, the endpoint action is q p^-1 on the
corner and edge sites. Thus at most |Q_a(c)| |Q_b(c)| endpoint actions
are possible for that c. Summing over c and over both 11/12 split orders
is an upper bound even when products or endpoints overlap.

The native enumerator matches two independently normalized half routes
of at most six turns. Adjacent same-face reductions and commuting swaps
give the normal grammar. A route can be split and each half normalized
independently without changing its action or increasing its length.
The script groups centre colours under the 48 move-conjugating
symmetries fixing the full solved state. The action count is constant
on each such orbit. It checks the symmetry conditions before counting.

| Centre radius | Centre colours | Upper bound, both split orders |
| --- | ---: | ---: |
| 1 | 17 | 250,055,562 |
| 2 | 225 | 1,456,480,122 |
| 3 | 2,913 | 7,432,196,730 |

The existing centre-site kernel calculation gives at least
2,759,049,216,000 legal centre-solved coloured states. The radius-three
fixed-orientation bound is at most 0.270% of this number. This comparison
is scoped to the specified midpoint condition and orientation. The
physical goal admits free rotations, and this calculation does not
bound routes starting at every goal frame. Paths through more distant
centre colours or at other splits remain possible.

The native census is computational. The Lean
`NearCheckpointCapacity.lean` proves the abstract grouped-product
cardinality bound. Its linkage to the concrete inventories remains a
separate obligation. The small-depth test compares the native census
with the unpruned full move tree through depth four.

```sh
python3 -B lower/h200/global_checker_checkpoint_near_test.py
python3 -B lower/h200/global_checker_checkpoint_near.py /tmp/near-r3.json --radius 3
```

The full radius-three calculation took about 609 seconds on the local
CPU. The frozen reports contain representative colours and counts.
