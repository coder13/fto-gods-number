# Frozen repeated-edge stripe audit

The script measures the 48 frozen producer panels using the union of their
two verified native masks. It chooses the fixed centre row with the most
observed targets, breaking ties by edge, side and row. It then floods the
opposite centre rows under the opposite faces to identify the actual sectors.
The denominator is the size of the opposite-row orbit times 11,520 corners.
All edges are distinct in this input. The script rejects repeated edges
because these would require an additional union.

The largest observed fixed-row union is 2,480 targets in pair 06, edge
80061. Its opposite rows belong to one orbit of size 11,520, giving
132,710,400 targets and 132,707,920 holes in this frozen inventory.
The observed fraction is approximately 0.00187%. This is a selected
maximum by number of hits, not a random sample or the maximum density.
These holes are unobserved by these two banks, and could be covered by
other inventories. No global novelty or diameter claim follows.

Run from the repository root

```sh
python3 -B lower/h200/global_checker_frozen_stripe.py \
  lower/h200/results/family-wave/repeated-edge-v1
```

The output is stored in
`lower/h200/results/family-wave/frozen-stripe-audit.json`.
The script checks mask hashes against each frozen report. Source witness
replay belongs to the producer audit. The stripe calculation is a native
computational check, not a Lean proof.

## Maximum observed sector density

The optional `--densest-sector` mode partitions all 369,600 balanced
rows on each palette by the actual opposite-face action. Both palettes
have orbit sizes 640, 1,440, 1,920, 2,880, 5,760 and 11,520, with
multiplicities 6, 6, 6, 8, 24 and 16. It scores each observed fixed-row /
opposite-orbit sector using exact rational arithmetic.

The highest density among all 48 panels is pair 03, edge 51853,
with 1,861 / 22,118,400 targets, or 0.008414%. There are 22,116,539
unobserved targets in that sector for those banks. No other sector with
zero observed targets can improve this maximum. See
`frozen-stripe-density.json`. Run the command above with
`--densest-sector` to reproduce it.
