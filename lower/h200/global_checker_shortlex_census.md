# Exact short-scramble identity census

Enumerate locally normal scrambles in increasing length and face-first
lexicographic order. Keep the first representative of each labelled
60-site permutation. A later scramble with the same permutation is a
safe shortlex replacement. Only canonical prefixes need expansion.
The dictionary compares complete permutations, including on hash collisions.

A finite suffix dynamic program counts locally normal scrambles avoiding
the resulting forbidden substrings. This overcounts reachable positions,
since different surviving scrambles may reach the same position.

Through length six the program derives 944 rules at depth five and 23,596
at depth six. An independent Python replay checks every replacement and
its strict shortlex decrease. The SHA256 in the saved report identifies
the generated rule stream.

The cumulative length-23 count falls from
49,564,115,032,967,165,567,896,353 to
46,162,064,534,825,384,712,187,140, a reduction of about 6.86%.
The latter remains about 1,470 times the rotation-class population.
This counting route therefore does not establish a distance-24 state.
The count is computational and has no new Lean formalization.

```sh
python3 -B lower/h200/global_checker_shortlex_census.py --depth 6
```

`ScrambleReplacement.lean` proves that equal labelled-site traces can
replace a segment in any prefix and suffix without changing the result.
A nonincreasing length preserves a solution bound. The individual
generated identities and the suffix-count DP are checked computationally,
not yet in Lean.
