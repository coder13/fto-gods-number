# Family 1408 partial checkpoint

The compressed TSV contains 11,516 distinct physical solutions through
23 turns. It combines the H200 pilot, the Bespin search through shard
461 and one CPU-screen witness with symmetry lifts. Four corner rows
remain without a supplied solution at this checkpoint. Their absence
does not establish a lower bound.

From the repository root, reproduce the independent replay with

```sh
gzip -dc lower/h200/results/pilot24/catalogue.gz > /tmp/fto-catalogue
python3 -B lower/h200/check_partial.py lower/h200/results/1408/replay.tsv.gz \
  --catalogue /tmp/fto-catalogue --family 1408
```

Each line contains a native corner row, 72 physical stickers and a
solution word. The checker verifies the body and both representations.
This is positive evidence only. The live search has continued beyond
this checkpoint.
