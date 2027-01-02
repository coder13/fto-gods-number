# Alternating routes with a limited number of long runs

For routes of at most k alternating nonidentity runs, permit at most M
runs of exact subgroup price greater than L. All other runs have price
at most L. The native DP counts labelled action tuples after safe
commuting slides, with the same cancellation guards as in
`global-checker-run-excess.md`. For a slide it checks that the number of
long runs cannot exceed M using upper bounds on the changed prices.
The DP includes both starting boards and 12 goal frames.

At budget 23, L=3, M=1 and k=7, the tuple upper bound is 12.192806%
of the fixed-frame legal-product census. At k=8 this bound exceeds
100% and is inconclusive. At budget 21, k=8 the upper bound is
12.719357%. These are not achieved coverage figures. The census and
price profiles are native computational premises.

Reproduce with `python3 -B global_checker_one_long.py` and
`python3 -B global_checker_one_long_audit.py`. The audit checks
normalization on shallow labelled endpoints only.
