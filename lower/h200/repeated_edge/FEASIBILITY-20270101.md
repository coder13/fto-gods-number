# Feasibility checkpoint

The global 23-turn proof remains open. The current source and replay
experiments do not supply a complete target schedule or a lower bound
on fresh yield over the whole census.

The earlier independent review's conditional volume equivalent was
127.51 days (3,060.24 hours) at its 21.677-second warm panel rate.
That is 4.25 times the 720-hour allowance. It assumes the panel's
conservative partial-credit yield can be extended across the census.
It is not a completion ETA. The all-touched-slots calculation gave
125.80 days and deliberately credited duplicates. See the review's
`review/README.md` for the counting assumptions.

The compact snapshot experiment changed mean cold startup plus
generation of the 12 frozen source banks from 20.01 s to 10.91 s on
the Mac. Building it cost 22.06 s. The result does not measure A40
generation or change the number of distinct solved positions.
A persistent generator already amortizes startup. The native quotient
experiment took 9.85 s versus 9.27 s end to end on the three-pair CPU
replay panel, including compilation. Neither improvement justifies
multiplying the global forecast by an isolated stage speedup.

The 16- and 17-turn extension pilots found no new complete blocks
against their supplied inventories. The three-turn-middle fibre bound
is 2.40369 times the normalized population for at most six alternating
runs, down from 2.40443. It is too loose to exclude that route or
establish coverage. No new GPU rental was used for these tests.

A defensible 720-hour schedule still needs a globally exhaustive
ownership partition, verified fresh yield including residual holes,
costs for the difficult strata, and a proof linking the certificates
and census to the physical puzzle. Measure all-in throughput on
held-out strata before extrapolating or renting a production run.
