# Seventeen-turn entry pilot

The same frozen 3,751 thirteen-turn prefixes were extended by four
unrestricted normal turns. The full-site join found 1,911 alignments
in 1,335 root groups among 112,890,096 extensions. Dual-model replay
and intersection with the 14/15/16-turn masks found no newly closed
groups. The best improvement among previously untouched groups was
32 to 26 missing tails. Generation took 17.95 seconds and audit
2.73 seconds on the Mac, excluding compilation. This bank gives no
new complete-block credit.

Reproduce using the weighted16 input export and receipt extraction
in global-checker-weighted16.md, then run

```sh
D=lower/h200/results
c++ -O3 -std=c++17 lower/h200/global_checker_weighted17.cpp -o /tmp/fto-w17
/tmp/fto-w17 data/family-wave/strip/stream/weighted-prepend-all-inputs \
  /tmp/fto-w16-input /tmp/fto-w17-joins.tsv
cmp /tmp/fto-w17-joins.tsv "$D/global-checker-weighted17/joins.tsv"
python3 -B lower/h200/global_checker_weighted17_audit.py \
  /tmp/fto-w16-packed/inputs/receipts.tsv /tmp/fto-w16-input/tokens \
  /tmp/fto-w17-joins.tsv /tmp/fto-w17-audit.json \
  --prior14 "$D/global-checker-weighted-multi/joins.tsv" \
  --prior14 "$D/global-checker-weighted-multi4/joins.tsv" \
  --prior15 "$D/global-checker-weighted15/joins.tsv" \
  --prior16 "$D/global-checker-weighted16/joins.tsv"
```
