# Run-price profiles

The run-capacity bound can be partitioned by the sorted multiset of shortest
nonempty run prices. Each profile contributes 24 times its multinomial number
of orderings times the product of the subgroup histogram entries. The factor
24 counts both starting sides and all 12 goal frames.

| Runs | Budget | Largest profile | Share of representations | Top ten share |
| ---: | ---: | --- | ---: | ---: |
| 6 | 23 | 1, 2, 3, 4, 6, 7 | 4.560246% | 31.047198% |
| 7 | 21 | 1, 2, 2, 3, 4, 4, 5 | 4.835161% | 37.688327% |
| 8 | 21 | 1, 1, 2, 2, 3, 3, 4, 5 | 7.808627% | 40.434579% |

These shares describe representations in the counted grammar. Multiple
representations can reach the same state, and no target distribution or
coverage probability follows. A restricted price-profile search needs a
held-out full-state yield and cost measurement before it can be preferred.

Reproduce from the repository root with

```sh
python3 lower/h200/center-fibers-audit/run_price_profiles.py
```

The script checks the profile totals against an ordered convolution. The
histogram and legal-product premises are documented in
`lower/h200/global-checker-run-capacity.md`.
