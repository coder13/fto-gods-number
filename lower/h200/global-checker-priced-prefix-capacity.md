# Capacity of a charged prefix, short triple and B tail

Fix decoded frame 3, the 15 pinned sources, the five-turn access and
the B-only final segment. Allow an arbitrary prefix after any source,
then a proper ABA or BAB triple with middle cost at most two and outer
cost sum at most five. Both orientations and every affordable B tail
are included. No prefix-radius restriction is imposed beyond the total
budget.

The native upper bound on the number of distinct slice-12 states is

| Total budget | Upper bound | Fraction of slice | Remaining at least |
|---:|---:|---:|---:|
| 21 | 140,643,901,467,492 | 0.0137921% | 1,019,603,946,332,132,508 |
| 23 | 7,912,750,506,374,920 | 0.7759542% | 1,011,831,839,727,225,080 |

The denominator is 1,019,744,590,233,600,000 under the legal-product
census. The upper counts tuples with multiplicity, so the remainder is
a lower bound, not an exact union complement. This rules out full-slice
supply by this particular grammar at either budget. It gives no
unrestricted distance lower bound and no additional solved states.

## Counting argument

On the 12 selected center sites, all sources agree with frame 3.
Every move preserves the site set and each B move preserves the
frame's readings there. The checked selector and access map identify
these readings with the literal slice-12 test.

Normalize the arbitrary prefix using `Fto.Lower.Normal.normalize`.
It preserves the full endpoint at its starting state and does not
increase length. The resulting words forbid adjacent same-face turns
and descending opposite-face pairs. Let N(h,q) count these words of
length h reaching selected palette q from the frame. The native dynamic
program tracks the last face and uses the physical move tables. The
transition rule is checked against the native move acceptance table.

For each board, enumerate its labelled actions through radius five
with shortest nonempty representatives. The identity has price two,
realized by a turn and its inverse, and no single turn is identity.
Replacing each displayed run by its representative preserves its
physical action and does not increase the charged length. Let G(t,q)
count the triples of these actions with total price t that carry q to
the target readings. All choices of middle action through price two
and both outer actions through combined price five are included.

Set C(h,t) = sum over q of N(h,q) G(t,q). Let H(d) count B actions
of distance at most d, capped at radius 11. The upper bound at budget
k is the sum over the 15 sources, h and t of

    C(h,t) H(min(11, k - 5 - source_cost - h - t))

for nonnegative remaining budget. Source costs are zero for source 0
and five for the other fourteen. Each B-tail action contributes at
most one state. Multiple representations can only increase this bound.

The native calculation uses integer counts. The B histogram is rebuilt
independently, the selected-frame encoding and move rules are checked,
and a separate literal enumeration checks six shallow (h,t) cells.
The large projected dynamic program and cardinality census remain
computational evidence. The normalization theorem is kernel checked.

Run from `lower/h200`

    python3 -B global_checker_priced_prefix_capacity.py

The JSON contains the full C table and cumulative bounds by maximum
normalized prefix radius. The recorded run took approximately 3.1
seconds. No full-state search or paid compute was used.
