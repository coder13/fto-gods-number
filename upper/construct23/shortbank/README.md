# Short source bank

The bank contains the ≤18-turn portion of the stage-282 source ledgers
after six-turn labelled-site rewrites. Every improved word was checked
against the original full site permutation. The source ledger hashes and
body coordinates are included. The native target search uses a 5–7-turn
route cap and verifies body hash matches exactly.

```sh
python3 -B upper/construct23/shorten_ledgers.py --output /tmp/fto-improved
python3 -B upper/construct23/compact_shortbank.py /tmp/fto-improved/improved.tsv --output /tmp/fto-shortbank
c++ -O3 -std=c++17 upper/construct23/body_join_native.cpp -o /tmp/fto-join
python3 -B upper/construct23/shortbank_targets.py /tmp/fto-shortbank --native /tmp/fto-join --output /tmp/fto-short-targets
```
