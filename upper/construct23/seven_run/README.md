# Three deficient edge classes

This is a bounded positive-only experiment on legal full-state lifts of the three edge classes 018945ba2376, 0198465b32a7 and 0231784b956a. The frozen panel has four deterministic scramble-conditioned lifts per class. It is not a uniform sample of the fixed-edge fibre. Scramble words and solved-frame conventions are recorded in panel-v1/panel.json.

The ordinary direct solver solved 12/12 within 23 turns at a 3-second search budget per target. Eleven returned words contain at least seven alternating face-class runs. This establishes existence of those words, not a lower bound on the number of runs or optimal distance. The separate edge-first trial used four preselected geodesic edge paths per target followed by a 13-turn full-state search with a 1-second budget per path. It solved 0/12 in 48 attempts, taking 48.95 seconds wall time excluding bank construction. This does not exclude other edge paths or longer searches.

The native and geometric models replay the baseline words. SevenRunPanel.lean checks the 11 selected full-state witnesses to depth 23. Selection by run count is checked in Python, not Lean. The inventory intersection check covers the pinned indexed receipts, panels and completed-family bundles named in audit.py. Other live or implicit coverage can overlap.

From the repository root, with the existing solver tables built at /private/tmp/fto-construct23-tables and edge-tail built using cargo build --release --bin edge-tail from upper:

```sh
python3 -B upper/construct23/seven_run/edge_first.py /private/tmp/fto-edge-retry --tables /private/tmp/fto-construct23-tables
python3 -B upper/construct23/residual23/direct.py /private/tmp/fto-baseline-retry.tsv --tables /private/tmp/fto-construct23-tables --targets upper/construct23/seven_run/panel-v1/targets.tsv --ms 3000
python3 -B upper/construct23/seven_run/certify.py
python3 -B upper/construct23/seven_run/audit.py
```

The last two commands check the frozen baseline, not the fresh retry. Compile SevenRunPanel.lean with the repository Lean environment. Fresh timed searches may return different words. The original capped edge bank is included for reproduction. The subsequently supplied complete edge bank was not searched in this pilot.
