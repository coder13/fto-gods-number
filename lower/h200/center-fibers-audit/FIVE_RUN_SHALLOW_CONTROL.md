# Five-run join shallow control

The target-first five-run join agrees with an independent unrestricted
full-state BFS through depth five on four planted bodies. The comparison
includes all 11,520 corner rows and all 12 goal frames for each body.
It checks minimum prices as well as membership. The BFS visited 486,001
states and each planted body had one matching corner row.

This checks the implementation at shallow depth on four bodies. It does
not establish completeness at depth 23 or prove any entire slice. The
join still depends on the native core/trit factorization and legal product.

Reproduce from `lower/h200` with

```sh
python3 -B center-fibers-audit/verify_five_run_join_shallow.py
```

The seed and planted states are in `five-run-shallow-control.json`.
Elapsed time may vary.
