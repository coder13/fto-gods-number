# Pooled family batch 206

The bounded target-owned pilot considered the 23 stage-270 candidate bodies from wave 205's frozen screen. It checked all two-turn offers for those bodies, including offers with more than 64 individual holes. It found 182 matching offers and improved the pooled missing count on 11 bodies. Most improvements were one corner. This is a comparison of offered coverage, not globally new coverage.

The four selected bodies had 23, 23, 24 and 25 pooled holes. Indexed receipts reduced the combined panel to 95 full states. Depth-four reuse solved 28, and direct search solved the remaining 67 within the 15-second budget. All four ledgers passed native, physical and Lean verification. The inventory audit covers named complete-body inventories only.

The screen can be reproduced with `targeted_offer_union.py neighbor-wave205/screen.json OUTPUT --count 23` from this script's directory, followed by `known_receipt_screen.py OUTPUT/screen.json OUTPUT/known.json --before-round 206`. Source and output screens are preserved here and in wave 205. The full-family results are in `bundle`.
