# Removing unaffordable entries from the overlap allowance

This refines the selective lower bound in global-checker-cross.md.
It uses the same charged AB keys and their swapped BA copies. It does
not count AA positions by assuming that they are disjoint from BA.

Run global_checker_line_trim.py and global_checker_line_trim_test.py from
lower/h200. The former checks agreement with the frozen cross report,
rebuilds the first checkerboard distance histogram, and uses exact integer
square roots. It took 1.45 seconds, excluding the earlier native censuses.
The second tests 1,000 small incidence tables by direct rational arithmetic,
including duplicate keys and independent trit permutations.

## Local inequality

Use the notation from the cross report. Fix a free edge group, first
palette orbit U, and last trit b. There are m normalized middles. For
a middle of length d, its g=11520 different first core actions give
distinct second rows, partitioned by W. For a row indexed by c, set
r(c) to the number of first trits a for which its remaining ball b'
has 10 b' ≤ 933120. It contributes nothing for those trits under
selective pricing. A different representative per middle may permute
the core indices and trits, but a single actual middle is chosen for
all its keys. Its first trit distances therefore have the original
histogram. First trits fix the solved palette, so varying a does not
change the row or the orbit W. The last trit b is unrestricted in
the hull. This distinction is necessary for the calculation.

For each a and W, bound the squared retained count by m times the sum
of squared counts per middle, as in the original argument. Even if a
deleted occurrence is retained via another middle this remains valid,
since the right side counts retained occurrences with multiplicity.
For one middle and W, each ordered pair of rows loses at least
max(r(c),r(c')) trit settings from its old squared count. Put
s=10000 and f(c)=floor(s sqrt(r(c))). The loss is at least
f(c)f(c')/s². Summing ordered pairs and applying Cauchy gives

    Σ_W (Σ_{c in W} f(c))² / |W| ≥ (Σ_c f(c))² / 369600.

Write R_d for the squared sum on the right before division. The old
coefficient on the squared counts is m h / |W| where h=g/|U|.
After all 81 final trits, the removable allowance in D for this
middle is at least 81 m h R_d / (369600 s²).

## Recovering the sum without another scan

Let m_j count middles through j locally, m=m_8, and let
Q_j=Σ μ h m_j² be the frozen moment column with edge multiplicity μ.
Since R_d=0 through five, telescope at d=6,7,8. The coefficient of
each difference R_d−R_{d−1} is bounded below by

    Σ μ h m (m−m_{d−1}) ≥ Q_8 − floor(sqrt(Q_8 Q_{d−1})).

The floor uses integrality of the cross term. This is a deduction
from the old *upper bound* on D, not a claim that the actual hull
lost this much mass. In the units gD used by the checker it removes
at least 2,461,284,413,654,573,055,236. The old net pricing stays
unchanged. The revised lower bound modulo rotations is
115,082,914,304,110,106,968. With the independently separated nonfree
subset in global-checker-line-orbit.md this becomes
115,082,915,001,821,469,568 (0.36641119% of the legal product census).
This replaces the previous bound. It does not add the old total twice.

PaletteTrim.lean checks the pair inequality, the integer root step,
the numerical deduction given its coefficient bounds and the final
conditional selective inequality. The sector decomposition, Cauchy
applications, spectral norm, native histograms and physical census
linkage are still outside this kernel check.
