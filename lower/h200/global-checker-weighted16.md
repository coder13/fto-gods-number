# Sixteen-turn entry pilot

This extends the same 3,751 frozen thirteen-turn prefixes used by the
fifteen-turn pilot by three unrestricted normal turns. It joins full
60-site actions to the frozen A roots. Each alignment leaves seven
turns for the 32 outstanding ten-turn tails. The audit replays each
entry in both puzzle models and intersects its missing-tail mask with
the supplied fourteen- and fifteen-turn inventories.

The 8,732,328 extensions produced 142 alignments in 112 root groups.
The best changed group went from 32 to 18 missing tails. No group
closed. Generation took 2.97 seconds and audit 2.43 seconds on this
Mac in the recorded run, excluding compilation. These are scoped
results for this prefix bank. They give no new complete-block credit.

Reproduce from the repository root with fresh temporary paths

```sh
D=lower/h200/results
mkdir -p /tmp/fto-w16-packed
tar -xzf data/global-checker-packed-20261231.tar.gz -C /tmp/fto-w16-packed inputs/receipts.tsv
python3 -B lower/h200/global_checker_weighted15_inputs.py \
  "$D/global-checker-weighted-multi4/tokens.txt" /tmp/fto-w16-input
c++ -O3 -std=c++17 lower/h200/global_checker_weighted16.cpp -o /tmp/fto-w16
/tmp/fto-w16 data/family-wave/strip/stream/weighted-prepend-all-inputs \
  /tmp/fto-w16-input /tmp/fto-w16-joins.tsv
cmp /tmp/fto-w16-joins.tsv "$D/global-checker-weighted16/joins.tsv"
python3 -B lower/h200/global_checker_weighted16_audit.py \
  /tmp/fto-w16-packed/inputs/receipts.tsv /tmp/fto-w16-input/tokens \
  /tmp/fto-w16-joins.tsv /tmp/fto-w16-audit.json \
  --prior14 "$D/global-checker-weighted-multi/joins.tsv" \
  --prior14 "$D/global-checker-weighted-multi4/joins.tsv" \
  --prior15 "$D/global-checker-weighted15/joins.tsv"
```
