# Exact four-factor decision diagram probe

The four levels are corners, edges and the two centre site sets. Each move
permutes each set independently. The diagram computes the union of the
previous ball and its 16 move images. Equal suffix nodes are shared.
The explicit control compares the entire represented set with a direct
full-site breadth-first expansion at every tested depth.

At depth five the `cabe` order contains 486,001 states, 392,283 live
nonterminal nodes and 872,773 live arcs. An illustrative layout with
32-bit symbol and child IDs and two 32-bit fields per node uses 10,120,448
bytes before construction storage. A fixed-width rank layout needs only
80 bits per full state, or 4,860,010 bytes for these states. The rank
widths are 14 corner bits, 28 even-edge bits and 19 bits per balanced
centre palette. The rank serializer is not implemented here.

At depth four the three tested orders also exceed the 80-bit explicit
layout under the same illustrative diagram layout. The Python construction
peaked around 1.06 GB at depth five, including the explicit control and
intermediate nodes. This pilot does not rule out a different representation
or compression at greater depths. It gives no evidence that the current
four-level diagram can carry the full 23-turn proof.

Reproduce with

```sh
python3 -B lower/h200/global_checker_mdd_probe.py --depth 5 --order cabe
python3 -B lower/h200/global_checker_mdd_probe.py --depth 4 --order eabc
python3 -B lower/h200/global_checker_mdd_probe.py --depth 4 --order abce
```

The experiment is computational. It has no new Lean coverage theorem.
