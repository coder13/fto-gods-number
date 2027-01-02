# Inverse projected routes after first move 3

    python3 -B global_checker_reverse3.py /tmp/inv15-039.tsv --batch 012456789abcdef --inverse
    python3 -B global_checker_eight_prices.py /tmp/inv15-039.tsv --inverse

Projection generation 85.82s (78.15s native including compilation).
Pricing, rechecking inverse mappings, import controls and writing inputs
17.59s. All 25,142 projected routes passed the physical projection and
frame checks. Actual middle runs still need reconstruction and costing.
Use four/mapping.json and global_checker_eight_panel.py with --inverse.
Use prices.json for hashes and per-direction probe counts. Probe order
25bf470e916ad8c. The prior inv3 ledger is separate. No new credit.
