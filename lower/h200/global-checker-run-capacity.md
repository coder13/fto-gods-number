# Global bound by checkerboard run count

A run is a contiguous word using only faces in A or only faces in B.
This bound allows arbitrary run lengths, arbitrary interleavings within
each run, both starting sides, and all 12 goal frames.

Let h[d] count labelled subgroup actions at shortest checkerboard distance
d. Native BFS in `End` checks both groups and their common histogram

    d     0  1  2   3    4     5      6       7       8       9     10  11
    h[d]  1  8 48 288 1728  9896  51808  220111  480467  166276  2457  32

For k runs and budget D, at most

    24 * sum_{d <= D} [z^d] (sum_j h[j] z^j)^k

visible states are covered. For each word, replace each run by a shortest
word for its labelled subgroup action. This cannot increase cost or change
its action. Empty runs permit padding. Each tuple of subgroup actions and
a goal frame yields at most one visible state. The factor 24 counts the
two starting sides and 12 frames. Duplicate states, including duplicates
between frames and orders, only make the bound looser.

The native legal-product census for one fixed frame is
11520 * (12!/2) * 369600² = 376897600550338560000000. The use of this
denominator assumes the independently checked product factorization of
the legal state space. It is a count of visible fixed-frame states, with
no paired-symmetry quotient applied.

| Runs | ≤21 upper | ≤23 upper |
| --- | ---: | ---: |
| 4 | 0.04621285% | 0.80781407% |
| 5 | 0.94303215% | 24.80947523% |
| 6 | 10.47841954% | 355.88940638% |
| 7 | 81.17329506% | 3335.63271987% |

The table above uses padding. The sharper bounds count each possible
number of nonempty runs once. Delete the identity from h to get h+, then
use 12 + 24 * sum_{r=1}^k sum_{d<=D} [z^d] h+(z)^r. Removing a
shortest identity run may merge its neighbors, so every represented
state still has a decomposition counted by this expression.

| At most runs | ≤21 upper | ≤23 upper |
| --- | ---: | ---: |
| 4 | 0.04462349% | 0.80002482% |
| 5 | 0.76188929% | 21.59639388% |
| 6 | 6.26471283% | 240.69423153% |
| 7 | 32.29383932% | 1577.91746889% |

Values above 100% give no useful bound. In particular, reaching 50% at
≤23 requires words with at least six runs. At ≤21, reaching 10% requires
at least seven runs and reaching 50% requires at least eight. These are
necessary conditions, not evidence that the larger languages attain the
thresholds. There is no unrestricted-distance exclusion.

## Fixed-edge stripe check

The companion priced stripe test fixes the edge and side-0 palette of
physical_samples[0] in `results/global-checker-four-run-compressed.json`,
and varies the other balanced palette and all corners. It includes all
frames. Its population is 369600 * 11520 = 4257792000 under the same
legal-product premise.

For each compatible edge trit tuple, the fixed palette determines a list
of possible pairs of cores on its side. The other two core factors are
free. Convolve the exact charged prices of those free factors with the
fixed-side pair price histogram. Each factorization yields at most one
state in the stripe. Summing without dedup gives upper bounds of
495043404 at ≤21 and 1059441242 at ≤23. Thus at least 3762748596 and
3198350758 states, respectively, cannot be reached by four runs. This
is a restricted-language obstruction. It is not a lower bound on full
FTO distance.

The separate unpriced projection enumerates the two 369600-palette
orbit partitions. It admits every variable palette at both budgets when
core prices and corners are ignored. It therefore cannot certify any
full-state coverage by itself. The priced bound retains actual run costs.

For the one fixed body in the stripe, the target-first membership
algorithm in `global-checker-adaptive-four-run.md` gives exact distinct
counts 423 and 1147, respectively. The stripe upper is a representation
count and need not be attained. No historical global novelty is asserted.

## Reproduction

From `lower/h200`

```sh
python3 global_checker_run_capacity.py > results/global-checker-run-capacity.json
python3 global_checker_adaptive_stripe.py > results/global-checker-adaptive-stripe.json
python3 global_checker_adaptive_stripe_capacity.py > results/global-checker-adaptive-stripe-capacity.json
```

The stripe calculation includes a depth-four full-state BFS control.
The global and stripe bounds use native subgroup BFS and arithmetic;
they have no new Lean linkage. The product census and move model remain
computational premises. The fixed-body positive words are dual-replayed
in the separate four-run audit.
