# Priced pre-triple center gate

For decoded frame 3, let F be its 12 selected center readings on S[0].
Every B move preserves those readings and their site set. For a legal
pre-triple state x, consider a short triple m with middle cost at most
2 and outer costs summing to at most 5. A subsequent B-only word can
end with reading F exactly when x's reading is F pulled back through
some such m. The minimum price of that triple is the minimum over the
recorded words for the corresponding balanced palette.

The table contains all 369,600 possible palette ranks implicitly.
A missing rank means no qualifying triple reaches F. Entries contain
the minimum triple price and one word attaining it.

| Maximum triple cost | Reachable palettes |
|---:|---:|
| 3 | 477 |
| 4 | 6,069 |
| 5 | 52,845 |
| 6 | 239,923 |
| 7 | 356,347 |

There are 13,253 unreachable palettes even at cost 7. A candidate
route with prefix cost h, B suffix cost d and the common five-turn
access must satisfy
`5 + h + price_for(x, frame, prices) + d <= 21` for a 21-turn
certificate. This is an exact projected precondition for that
particular route grammar. The other centers, edges and corners still
require a full-state match and a charged witness.

The lookup is available through `read_prices()` and
`price_for(x, frame, prices)` in
`global_checker_short_triple_palette.py`. It uses the lexicographic
rank of the four balanced colors in sorted byte order.

## Evidence

The native enumerator considers 7,060,480 shortest-board-action
tuples in both orientations. All retained words were replayed on the
full native state to check the projected reading. An independent
Python enumeration agrees through price 4. This is computational
evidence. No new Lean theorem or full-state coverage is claimed.

From `lower/h200` run

    python3 -B global_checker_short_triple_palette.py
    python3 -B global_checker_short_triple_palette_audit.py

The first command took approximately 47 seconds locally, mostly
in individual witness replay. The second audits the frozen table
without rebuilding it. The table and its uncompressed SHA-256 are
recorded in `results/global-checker-short-triple-palette*`.
