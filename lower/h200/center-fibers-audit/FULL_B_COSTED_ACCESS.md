# Costed access to the frozen full-B orbit

The uniform 16-turn certificate leaves seven moves for access. A more
generous rule charges the actual frozen head, a B word and the frozen
tail. The head and tail have lengths four and one. Let h[d] be the number
of labelled B actions with shortest word length d. The native subgroup
BFS gives 933,120 actions, with maximum d = 11.

Let W(k) count locally normalized face-turn words of length at most k.
Every word has a representative no longer than itself satisfying this
adjacency grammar. For a B action of price d, at most W(18-d) access
words can fit the literal 23-turn charge. For each such word, action
and paired symmetry, invertibility gives at most one starting state.
Consequently the following bounds the entire fixed-frame state space
covered by this route, even before removing collisions.

```text
576 × sum_d h[d] W(18-d)
  = 169,474,673,475,792,096,804,864
```

The native legal-product count is
376,897,600,550,338,560,000,000 states. The upper bound is
44.965708% of that population. At least
207,422,927,074,546,463,195,136 states remain outside this charged
route class under that count.

The result applies to the frozen head/B/tail route and its 576 paired
images, with arbitrary access charged literally. It does not veto
other anchors, other interleavings, or solutions that shorten the
concatenation across seams. In particular it is not a lower bound
on unrestricted distance. A tighter calculation uses the existing 24,540 verified labelled-site
shortlex identities through depth six. A shortest, then lexicographically
least access word cannot contain a decreasing identity. Counting words
avoiding those patterns gives a 23-turn ceiling of
161,494,594,897,583,917,684,224 states, or 42.848401% globally.
At least 215,403,005,652,754,642,315,776 states remain outside this
charged class under the native count.

The filtered ceilings at 21 and 22 moves are 0.258337% and 3.327059%.
These are fixed-frame global fractions, not selected-slice estimates.
The rule corpus digest and identity checks are in
`global_checker_checkpoint_capacity.shortlex_prefix_counts`.

For any other fixed head and tail with total length five and one
checkerboard subgroup, the same bound applies, since both sides have the
same native distance histogram. Even two such routes together cover at
most 85.696802% with the filtered bound before deduplication. At least three are necessary for
this route class to cover the whole census. This is only a necessary
capacity condition. Additional independently chosen anchors or
goal-frame conventions need separate accounting.

From `lower/h200` run

```sh
python3 -B center-fibers-audit/full_b_costed_access_capacity.py
```

The JSON records each distance bucket and its contribution. The script
checks native BFS path prices on 67 actions and uses the existing full
B BFS and legal-product census as computational premises. The numerical
bound is not a new Lean theorem.
