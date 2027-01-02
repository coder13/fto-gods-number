# Positive witness check of the priced gate

The saved B-selected-positive.tsv contains 80 physical rows. Native
and geometric replay pass all 80 at 21 turns. Canonicalization under
the 576 paired actions gives five full-state orbits, with 16 rows per
orbit. These are preselected positives and have no new coverage credit.

Reverse each solution to a goal-to-target word. Replace each board run
by a shortest word for its full labelled subgroup action, merging
adjacent same-board runs if needed. The script verifies full-site action
equality after normalization. All 80 supplied witnesses remain outside
the tested 8–9/10–11 priced gate.

| Label | Runs | Maximum head price | Distinct paired orbits |
| --- | ---: | ---: | ---: |
| B04 | 12 | 4 | 1 |
| B06 | 12 | 4 | 1 |
| B09 | 13 | 4 | 1 |
| B0a | 12 | 4 | 1 |
| B0d | 11 | 4 | 1 |

This establishes that the remaining language contains actual known
21-turn routes. It does not show that these targets lack a route in
another class. The 80 rows do not represent 80 independent cases.

Run `python3 -B global_checker_price_witness_audit.py PATH` in
lower/h200 with PATH pointing to the saved TSV. The output pins the
input SHA256 and records each normalized price vector and orbit.
The source is the review's followup/B-selected-positive.tsv, SHA256
bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c.
No solver is invoked.
