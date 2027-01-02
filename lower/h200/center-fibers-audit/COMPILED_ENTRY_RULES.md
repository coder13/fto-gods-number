# Compiling entry replacements into center conditions

Let an entry state be `x = goal · P U T`, where `U` is the window to
replace. For replacement `V`, compute the site permutation
`h = (U T)^−1 (V T)`. Choose a B action `b` with the same corner and
edge site permutations as `h`. For each center site `i` where the two
permutations differ, require `x[h[i]] = x[b[i]]`. These equalities imply
`x · h = x · b` on all 60 sites. Thus `goal · P V T` is a new entry in
the same visible B block. Charge `|P V T|` for that entry and the B-only
distance from `b` to the target for the tail. The resulting solution is
valid whenever the stated equalities hold. This is a sufficient condition
and does not assume every center permutation is attainable.

`repair_entry_pairs.py --compiled` builds the conditions from each window
and its tail. It checks the full visible state when a rule is applied.
The all-rules result matches the direct visible search on every row of the
149-intersection panel. The three experiments below exclude shortlex.

| Rules used | States covered at ≤21 | Remaining |
|---|---:|---:|
| Original entry pairs | 1,584,931 | 131,549 |
| Unconditional labelled rules | 1,713,359 | 3,121 |
| Center-conditional rules only | 1,590,950 | 125,530 |
| Both rule classes | 1,713,465 | 3,015 |

Conditional rules add 106 states beyond unconditional rules on this panel.
The compiled search encountered 14,265 unconditional and 7,453 conditional
window/tail/replacement combinations, with 3,535 distinct equality lists.
Those are candidate rule counts, including trivial rules. They do not
measure distinct solved states or general prevalence. Eight examples in
`compiled-repair-summary.json` were independently dual-replayed.

The results suggest that labelled word replacements account for most of
the gain in this panel. They give no complete-slice proof and do not
establish novelty against the historical catalogue.

From `lower/h200`, with the archived inputs present, run

```sh
for kind in all unconditional conditional; do
  python3 -B center-fibers-audit/repair_entry_pairs.py \
    --width 3 --windows --visible --compiled --rule-kind "$kind" \
    > "/tmp/fto-compiled-$kind.json" || exit 1
done
python3 -B center-fibers-audit/summarize_compiled_repairs.py \
  /tmp/fto-compiled-all.json /tmp/fto-compiled-unconditional.json \
  /tmp/fto-compiled-conditional.json
```

The summary includes pinned input hashes. Runtime is omitted from it.
