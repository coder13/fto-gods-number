# Fixed center-pair bound with charged interleavings

Fix both named center palettes, each consisting of four colors repeated
three times. The native fiber has 2,759,049,216,000 edge/corner states.
Consider any solved frame, either alternating order, at least two
checkerboard factors, seams of at most two turns, and an arbitrary prefix.

For each side, enumerate the 15,400 partitions into four triples. The
active core has at most 18 elements fixing the four named triples
individually. The script checks this from the 11,520 physical core actions.
The active core fixes the opposite side, and its trit factor fixes the
active side. These support properties are checked too.

Choose one A factor and one B factor. Fix the prefix, seams, all other
factors, and the two chosen trits. The two center constraints are
independent: at most 18 choices for each chosen core can match its side.
For each trit, take the 18 cheapest core prices in the native distance
table. Their histogram M dominates the cumulative cost counts of any
18 possible choices. Here M = [1, 8, 48, 288, 1113] (trailing zeros omitted).

Let H be the full checkerboard distance histogram and J = 1 + 64 z^2.
For r >= 2 factors and prefix length at most k, the number of matching
full states at budget D is bounded by 24 times the sum over j=0..k of
16^j times the cumulative coefficients through D-j of

    M_A(z) M_B(z) H(z)^(r-2) J(z)^(r-1).

The 24 counts 12 frames and two orders. The seam normalization from
`global-checker-interleaved-projection.md` applies. The bound counts
tuples, including repeated full states, and uses the cheapest possible
prices even when those choices cannot satisfy the target.

For two factors, at either D=21 or D=23, the upper bounds for prefixes
through 0, 1, 2, 3 are 3,316,191,840; 56,375,261,280;
905,320,372,320; and 14,488,442,148,960. Thus even two prefix turns
cannot cover a full fixed-center fiber by this route. Three turns make
the bound inconclusive. For three or more factors the bound is already
inconclusive without a prefix; use the stronger selected-slice projection
bound where applicable. This supplies no unrestricted distance exclusion.

Reproduce with `python3 -B global_checker_interleaved_stabilizer.py`.
The group inventory and fiber size are native computational premises.
