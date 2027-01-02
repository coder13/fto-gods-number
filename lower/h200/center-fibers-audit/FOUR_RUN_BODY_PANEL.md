# Four-run membership on a predeclared body panel

The manifest was generated before the search with seed 20270103. It samples
two bodies from each of the 24 named slices. Each body has a uniformly
shuffled balanced opposite palette and a uniformly shuffled even edge row.
The native legal-product census supplies 11,520 corner rows per body.

For the two alternating four-run orders, all 12 frames and all shortest
checkerboard run prices, the factorized search found the following.

| Budget | Corner rows found | Bodies with a hit |
|---:|---:|---:|
| 21 | 190 / 552,960 | 27 / 48 |
| 23 | 3,998 / 552,960 | 46 / 48 |

All 3,998 retained witnesses passed native and independent sticker replay.
The handpicked slice-six body previously gave 423 and 1,147 of 11,520.
Its selection makes it unsuitable as a typical-body estimate. Two samples
per slice are still too few to estimate whole-slice performance reliably.

An independent edge-only join found 214 matching edge tuples across both
orders, all frames and all panel bodies. Slice 6 sample 1 and slice 23
sample 1 have no matching edge tuple at any cost in this language. This
does not exclude longer run orders or other solutions. The 4,101 charged
products collapse to 3,998 distinct full states across the panel.

The five-run edge screen finds a projected match in all 48 bodies, with
minimum edge-only prices from 5 to 10. It ignores centers and corners, so
these prices are lower bounds for full-state solutions in that language.

From `lower/h200`, using new output paths, reproduce with

```sh
python3 -B center-fibers-audit/four_run_body_panel.py \
  --manifest center-fibers-audit/four-run-body-panel-manifest.json \
  --output /tmp/panel.json --witnesses /tmp/panel.tsv.gz
python3 -B center-fibers-audit/verify_four_run_body_panel.py
python3 -B center-fibers-audit/verify_four_run_edges.py
python3 -B center-fibers-audit/five_run_edge_screen.py
```

The first command refuses to overwrite outputs. The verifiers read the
saved panel. Timings vary. The exact absence claims depend on the native
factorization and product census, not a kernel proof of the entire search.
