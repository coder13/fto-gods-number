# A–B–B–A priced family

`DoubleBScores` selects 384 heads from all 657 A-zero/one and B-zero/two
word combinations. Eight conserved A triple sums distinguish the selected
heads from one another and from the 158- and 105-head earlier families.
Each head admits the full labelled A orbit, giving 358,318,080 distinct
legal states within 14 turns. `image_key_cost` retains individual A-key
prices. `DoubleBWitness.witness` supplies the actual A–B–A word route,
with the B portion allowed to contain two turns.

The three families together contain 603,728,640 distinct fixed-frame
states within 15. No novelty relative to other banks or full-slice
coverage is asserted. These finite heads cannot alone supply a whole
named slice by the common-head criterion.

With project dependency oleans on `LEAN_PATH`, compile
`DoubleBScoreData`, `DoubleBScores`, then `DoubleBWitness` serially
using `lean -j1 -o "$OUT/NAME.olean" upper/construct23/NAME.lean`.
Regenerate the data with `python3 upper/construct23/generate_double_b_scores.py --lean /path/to/lean`.
The generator's score selection is independently checked by Lean.
