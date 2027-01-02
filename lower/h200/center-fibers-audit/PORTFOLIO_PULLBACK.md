# Two-choice portfolio pullback audit

The portfolio proposal permits a start to enter the short target set K in two turns. Two choices help only if the same starting corners rarely miss both destination catalogues. For an entrance p, we pull its destination's ≤21 certificate mask back through the actual corner permutation of p.

## Measured scope

The target partitions are the frozen 218-per-side portfolio in `portfolio-targets.json`. We selected the first four bodies in panel order with no zero- or one-turn entrance and at least two distinct two-turn actions into K. All eligible two-turn actions were tested. Each source has 11,520 corners.

| Source slice / sample | Entrances | Best two, common misses | All entrances, common misses |
| --- | ---: | ---: | ---: |
| 0 / 0 | 6 | 11,340 | 11,181 |
| 0 / 1 | 7 | 11,394 | 11,239 |
| 1 / 0 | 5 | 11,350 | 11,218 |
| 1 / 1 | 8 | 11,288 | 11,093 |

The destination bank used up to five alternating checkerboard runs, both orders and all goal frames. It contained 1,374 destination certificates across 26 bodies, each replayed in both models. The 74 entrance pairs had 0–3 common successes. Their common-miss counts differ from the independent reference by at most 2.688 corners. The sparse successes make that comparison weak evidence for any general correlation claim. The best pair is chosen after observing these masks.

A missing bit means no certificate in this bank. It does not exclude a ≤21 unrestricted solution. The experiment does not solve K or establish the portfolio's global coverage.

## Reproduction

From the repository root run

```sh
python3 lower/h200/center-fibers-audit/portfolio_pullback.py > /tmp/portfolio-pullback.json
python3 lower/h200/center-fibers-audit/portfolio_pullback_five.py --sources 4 > /tmp/portfolio-bank-build.json
python3 lower/h200/center-fibers-audit/portfolio_pullback_audit.py > /tmp/portfolio-pullback-five.json
```

The first command also writes the two-run control masks. The second builds and dual-replays the five-run certificate bank. The third replays the bank again, computes the actual pullbacks and checks sample concatenated words. The compressed masks use little-endian bit order with corner indices in sorted native corner order. The certificate and mask hashes in `portfolio-pullback-five.json` identify the uncompressed JSON payloads.
