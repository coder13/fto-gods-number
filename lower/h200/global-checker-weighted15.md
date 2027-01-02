# Fifteen-turn extension pilot

The pilot extends each of 3,751 frozen thirteen-turn scrambles by two
unrestricted normal turns. It joins the resulting endpoints to the frozen
A-block roots. A fifteen-turn entry has eight turns left to meet the
23-turn budget. For each alignment the audit tests which of the 32
possible ten-turn tails can be reached in eight turns.

The 675,180 extensions produced 45 aligned entries across 40 root
groups. Two groups went from 32 outstanding tails to 13. None closed.
The test combines these entries with the earlier fourteen-turn join
inventory only. It does not rule out other fifteen-turn entry banks.

Reproduce the input, join, and audit with fresh output paths:

```sh
D=lower/h200/results
python3 -B lower/h200/global_checker_weighted15_inputs.py \
  "$D/global-checker-weighted-multi4/tokens.txt" /tmp/fto-weighted15-input
c++ -O3 -std=c++17 lower/h200/global_checker_weighted15.cpp -o /tmp/fto-weighted15
/tmp/fto-weighted15 data/family-wave/strip/stream/weighted-prepend-all-inputs \
  /tmp/fto-weighted15-input /tmp/fto-weighted15-joins.tsv
cmp /tmp/fto-weighted15-joins.tsv "$D/global-checker-weighted15/joins.tsv"
python3 -B lower/h200/global_checker_weighted15_audit.py \
  /tmp/fto-weighted15-receipts.tsv "$D/global-checker-weighted-multi4/tokens.txt" \
  "$D/global-checker-weighted15/joins.tsv" /tmp/fto-weighted15-audit.json \
  --prior "$D/global-checker-weighted-multi/joins.tsv" \
  --prior "$D/global-checker-weighted-multi4/joins.tsv"
```

Extract the receipts from `data/global-checker-packed-20261231.tar.gz`.
The binary input directory is the frozen weighted-search input. The audit
replays each fifteen-turn entry in both puzzle models.
