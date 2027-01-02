# Trimming setup tails in the one-interruption bound

Consider solutions with at most 12 arbitrary setup turns followed by
(H^* a? H^*), where (H) is either checkerboard subgroup and (a)
is one opposite-face turn. The total budget is 23. This is a restricted
language, not all solutions.

Choose a shortest setup for each reachable position, then a shortlex
least setup of that length. If its last segment has a representation
in (H) no longer than the segment, move it into the adjacent
(H^*) part. This contradicts the shortest-setup choice. A nonempty
setup therefore cannot end with any such segment. In particular its
last move cannot belong to (H). Its interior also cannot contain a
verified shortlex replacement, since that would shorten the setup or
improve its lexicographic rank.

Let (p_d) count the locally normal length-(d) setups avoiding those
replacements and ending in no detected removable segment. Let (c_n)
be the upper bound on coloured endpoints of (H^*a?H^*) within (n)
turns from the fixed solved state. The bound for one side is
(sum_{d=0}^{12} p_d c_{23-d}). For each setup the endpoint map is a
site permutation, so it cannot increase the number of suffix endpoints.
Sum the two sides to obtain an upper bound. Inverse moves are included.

The script checks labelled identities in the pinned depth-six rule
stream, enumerates subgroup actions through depth six, and counts
prefixes with a finite suffix automaton. Only a removable segment
at the *end* of the setup is excluded for the tail test. The separate
shortlex rules are excluded anywhere. No endpoint overlap is subtracted.
The supplied suffix caps are taken from the v9 computational census.

The result is 139,814,387,074,601,263,856,952, or 4.45153 times the
rotation-normalized population. The v9 bound was 4.68115 times. Neither
bound rules out this language or proves global coverage. The finite
tail search found no additional removable words beyond a final
single checkerboard move at depths through six.

```sh
python3 -B lower/h200/global_checker_interrupt_trim_test.py
python3 -B lower/h200/global_checker_interrupt_trim.py --depth 6
```

The small-budget test compares exact reachable sets before and after
trimming and independently checks the prefix-count automaton. The
large count and the supplied suffix caps are computational evidence,
not a Lean proof.
