# Source-bundle scheduling on held-out windows

The frozen 48-pair fixture uses 12 sources and 96 source-edge banks. A
source must be generated once even when several banks consume it. This
CPU-only experiment selects whole source bundles using exact canonical
60-site keys, with dual-model replay of hits. It compares the best
training selection with the lexicographically first selection at the
same number of sources and banks. Enumeration first maximizes the
feasible source count, then the feasible bank count at that source count.
For the reported runs this is six sources and 48 banks, with 88 feasible
selections. This is an observed fixture comparison, not a global schedule.

| Training size per source | Holdout offset | Lex holdout | Trained holdout | Lex novel | Trained novel |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100,000 | 100,000 | 1,312 | 1,249 | 1,268 | 1,235 |
| 300,000 | 300,000 | 3,726 | 3,816 | 3,647 | 3,764 |
| 100,000 | 600,000 | 1,216 | 1,138 | 1,201 | 1,137 |

Novel means absent from the union of all training sources in that trial.
The 300,000-token trial overlaps the earlier windows, so these are not
independent statistical replications. Selection improved training yield
but did not consistently improve held-out yield. Do not deploy it as a
proven improvement. The reports include local setup, scan and replay times.
No A40 timing, global coverage or new full-body completion is established.

Run from this directory with a fresh output path

```sh
python3 -B source_bundle_holdout.py --tokens 100000 --holdout-offset 600000 --report /private/tmp/source-bundle-new.json
```
