# Local repair of archived entry pairs

The archived pair test found 149 block/trit intersections with the 24
selected center slices. Each intersection has 11,520 distinct states in the
native model. The two original 13-turn entries and B-only tails cover
1,584,931 of the 1,716,480 states at 21 turns.

For each entry, replace a contiguous three-turn window by a normalized word
of length at most three. Retain a replacement only when its full visible
state lies in the original B block. The corner and edge coordinates identify
the unique B action, and the code checks all 60 sites. Charge the actual
replacement word length and the shortest B-only tail. Finally try the
verified shortlex rules in both directions on recorded routes of cost at
most 24. Every successful shortening is replayed in both models.

This procedure covers 1,713,538 states at 21 turns, leaving 2,942. The
local replacements account for 128,534 additional states over the original
pair, and shortlex adds 73. All remaining states have recorded, dual-replayed
22- or 23-turn witnesses. The saved report includes one new 21-turn witness
per intersection and the 73 shortlex witnesses. The compressed TSV contains
the remaining witnesses and their block coordinates. The verifier replays
all 3,164 saved witnesses in both models and checks their coordinates.

These are fixed-frame intersections of an archived panel. The calculation
does not compare against the full historical catalogue, and it gives no
complete selected-slice certificate. A failed shortlex search supplies no
lower bound on the true distance. The reported union is the one found by
this particular bounded search.

From `lower/h200`, with the archived receipts, selected-slice manifest and
shortlex rule corpus present, reproduce using

```sh
python3 -B center-fibers-audit/repair_entry_pairs.py \
  --width 3 --windows --visible --shortlex --holes /tmp/fto-entry-holes.tsv \
  > /tmp/fto-entry-repair.json
gzip -dc center-fibers-audit/entry-repair-visible3-holes.tsv.gz \
  | cmp - /tmp/fto-entry-holes.tsv
python3 -B center-fibers-audit/verify_entry_repair.py
```

The JSON runtime varies. The receipt and manifest hashes are recorded in the
report. The uncompressed TSV SHA-256 is
`1264bef8f47a1683d2fd53120ac64b5ee44ce92f2f53789d2c0aa08dd2d51d1e`.
