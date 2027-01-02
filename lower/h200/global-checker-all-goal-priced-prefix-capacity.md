# Charged target-selected sources and the short-triple grammar

The fixed-15 veto is in [global-checker-priced-prefix-capacity.md](global-checker-priced-prefix-capacity.md).
Allowing a different source for every target does not help this grammar if
the source must itself have a charged word to a goal. Such a word is
reversible. Concatenate its reverse with the arbitrary head and normalize
the concatenation. The full endpoint is unchanged and the length cannot
increase. The source selection need not be computable or unique for this
upper bound.

The grammar retains the fixed five-turn access, followed by an arbitrary
charged head, a proper ABA or BAB triple with middle price at most two
and outer price sum at most five, then a B-only tail. Include all twelve
goal frames. Each board run is priced by its shortest nonempty labelled
representative, including the identity at price two. This is an upper
bound for any choice of more expensive representatives as well.

| Budget | Tuple upper bound in slice 12 | Fraction | Uncovered by this grammar at least |
|---:|---:|---:|---:|
| 21 | 291,433,110,485,016 | 0.0285790% | 1,019,453,157,123,114,984 |
| 23 | 29,649,434,802,897,384 | 2.907536% | 990,095,155,430,702,616 |

The named slice population is 1,019,744,590,233,600,000 under the
native legal-product census. These are upper bounds with multiplicity,
not exact covered unions. No new solved positions are credited.

## Argument and scope

For a source s with a word v to any goal g, and a head u from s, the
path from g to the head endpoint is back(v) ++ u. The theorem
`ChargedSourceAbsorption.absorb` proves the existence of a normalized
head from some goal, of length at most |v| + |u|, with the same full
endpoint. The proof uses the physical inverse and `Normal.normalize`.
The suffix can then be replayed unchanged. In particular the cost of
accessing a selected source cannot be omitted.

For each normalized head length h, count paths from every goal to the
12 selected center sites. For each selected reading q count triples of
price t that send q to the frame-3 reading. Their product summed over q
is C(h,t). The native DP tracks the last face and rejects equal faces
and descending opposite faces. The corresponding Lean normalization
and acceptance-table theorems are in `Fto.Lower.Normal`. For each h,t
multiply C(h,t) by the B action ball size H(k-5-h-t), with H capped
at radius 11. A B tail fixes the selected reading, and each action gives
at most one full endpoint. Sum over h,t. The five-turn decoding and
slice selector are checked by `check_encoding`.

This does not include free jumps to sources, extra paid segments, longer
triples, changed tail boards, or arbitrary choices of access and
transport. It is not a lower bound on unrestricted FTO distance. The
normalization/absorption lemma is kernel checked. The large projected
counts, legal-product census, and frame/selector correspondence remain
native computational evidence.

Run from `lower/h200`

    python3 -B global_checker_priced_prefix_capacity.py --all-goals

The full table is in
`results/global-checker-all-goal-priced-prefix-capacity.json`. The run
also checks the B histogram and independently enumerates shallow
head/triple cells. The fixed-15 numeric regression also passes with the
same implementation. The all-goal run took 3.54 seconds locally,
including compilation and checks. There was no full-state search.

With the repository's Lean toolchain built, check

    LEAN_PATH="$PWD/lean/.lake/build/lib/lean" ../lean-4.37.1-darwin_aarch64/bin/lean lower/h200/ChargedSourceAbsorption.lean

from the repository root. The absorption theorem uses only the standard
Lean axioms reported by `#print axioms`.
