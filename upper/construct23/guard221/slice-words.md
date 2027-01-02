# Mixed-center slice words

`GuardSliceWords.stable_iff` reduces preservation of a named side to
12 color comparisons using the already checked induced side permutation.
It is equivalent to the physical slice predicate for any state in that
slice, including repeated colors. `certificate` charges the entrance
and tail and permits all unrestricted pieces to change. The full target
must equal the physical replay, as in `target_of_replay`. The global
implication `upper_of_slice_replays` still requires a covering supply.

`GuardColoredTransport` is the stronger body-preserving special case.
Its guard compares actual colors at all 36 body sites and permits
permutation of same-colored sites. Three concrete colored controls and
two mixed-center controls passed Lean kernel checking. The latter
explicitly establish a changed center site.

The native audit uses the 26 pinned entrances and the existing
corner-complete bank, taking inverse correction words of length at most
17 and charging each entrance separately. It compares all 12 selected
side sites, deduplicates full 60-site states, and counts costs without
assuming distinct centers. It finds 64,250 slice-preserving states
across 1,022 body states. Their union with the prior explicit and
body-preserving banks is 67,616 literal states. The slice bank changes
opposite centers but does not change edges relative to its entrance.
The 16 exported controls passed native and geometric inverse replay.

The body-preserving subset has 43,661 states from this bank, including
4,713 not obtained by its labelled-body-fixed words. Of those 4,179
also lie outside the original 4,186 explicit states. These comparisons
are local to the named banks. They do not establish novelty against
other inventories. The numerical census and whole-bank replay linkage
remain native. The Lean results check the generic implication and the
five named controls, including their charged costs.

Reproduce from the repository root

    python3 upper/construct23/guard221/count_colored_tails.py MODEL_JSON upper/construct23/GuardMultiSliceCorners.lean lower/h200/center-fibers-audit/corner-complete.json.gz

Use the model and bank digests in colored-tail-count.json. The external
coordinator's 230 census has a different reported union and has not been
reconciled here. Neither census proves an entire slice.
