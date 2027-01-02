# Exact union of full B orbits with five- to ten-turn heads

For the fixed frame 3, selector (11,37), literal slice 12 and full B subgroup of Constructive's ProjectedHead, I count **215,850,923,172 distinct fixed-frame states within 21 turns**. This is about 0.00002117% of one named slice. The count is native and conditional on the project model. It is an exact union for this one architecture. It is neither a count after all paired symmetries nor a claim of historical novelty.

| Maximum head length | Distinct states in union |
|---:|---:|
| 5 | 1,866,240 |
| 6 | 13,063,680 |
| 7 | 104,855,472 |
| 8 | 1,424,668,176 |
| 9 | 17,113,317,768 |
| 10 | 215,850,923,172 |

The head length is the allowed cost outside a full B action, which costs at most 11. All selected-frame states are compared after applying the same bijective selector. Literal intersection with the 367,414 earlier B09 product and short-head states is zero. Intersection with the 59,454 center-correction states is 62. B03 is absent. These are literal intersections only.

## Counting without enumerating 215 billion states

Work in the direction from a goal. Write the word as b u, where b is in B and u is the inverse of the Lean head. Multiply site permutations in word order. A head is admissible precisely when u sends the goal's selected palette to the required pre-selector readings. The action of B on that palette fixes the colors. Adjacent turns on a common opposite-face axis reduce to a single turn or a commuting pair. If the front block of u contains any B turn, commute that turn to the front and absorb it into b. This never increases the cost of u and the replacement b still costs at most 11. Consequently the first block is one turn on A. Order all other commuting pairs by face index. The projected distance is five. Join five moves from the goal to zero through five moves backward from the target. There are 257,804 normalized matching spellings.

Write e, k and v for the edge, corner and opposite center permutations of u. The B action has independent edge trit t and corner key c. Its action on the opposite centers is a homomorphism ρ(c) because the 11,520-element core projects bijectively onto the corner action and trits fix those centers. These are the same B factors used by the project. The relative final corner is r = c k. At a specified r the required c is r k⁻¹. Hence the visible opposite palette is

    [goal colors · ρ(r)] · [ρ(k⁻¹) v].

The first bracket depends only on the desired corner. The second is a 12-site permutation attached to the head. The possible edges are exactly the 81 elements of the coset {t e}. Two such cosets are equal or disjoint. Thus a head is represented by its minimum edge coset member and its second bracket. A repeated key can be replaced by its cheapest representative. The 236,023 distinct keys occupy 67,501 edge cosets.

Within each coset, count distinct opposite colors separately for each first bracket, then multiply by 81. Of 11,520 possible first brackets, only 960 differ up to renaming the four colors. Each occurs 12 times and has the same collision pattern as all its renamings. Equal actions on repeated colors cause 4,386,858,588 duplicate endpoints even after identical keys are removed. The count explicitly handles those collisions.

For longer heads the same coordinates still work. Replace the multiplier 81 by the cardinality of a union of masks on the 81 edge choices. At each r and visible opposite palette, the mask for a head retains t e when the price of (r k⁻¹, t) plus the head length is at most 21. Compute this for each actual r because price need not be constant under color renaming. This extension has not been counted.

## Reproduction

Run from this workspace with the FTO checkout available via FTO_DIR or its default local path.

```sh
python3 -B followup/projected_pack.py
python3 -B followup/projected_count.py
python3 -B followup/projected_match_check.py
python3 -B followup/projected_check.py
```

[Key representatives · local file](../../research/local-data.tsv#L3) · [Union by depth](projected-count.tsv) · [Independent checks](projected-check.log) · [Normalized counts](projected-match-check.log)

The three space-separated columns are the hexadecimal 12-nibble edge representative, the opposite center permutation, and the outward u word, with leading zeroes omitted in the first two fields. Independent checks recount the normalized words using different splits, recompute every signature, directly count visible intersections through head length seven, and replay sampled physical words in both models.

## Cross-family and stripe checks

For the 15 ProjectedPalette entrances in the same selected frame, exactly **8,865,612** of the 13,996,800 states are in the pack. The union is **215,856,054,360** literal states. All 15 entrances use the same 81-edge coset as 1,049 pack keys. The first check groups corner-normalized opposite palettes by simultaneous renaming. The independent check compares 12,084,480 actual visible nonedge strings against the 15 families after verifying the common edge set. It confirms all per-entrance counts. This comparison gives no further symmetry or historical credit.

The original pack without those additions meets each of Global's five control stripes in one state under paired transports. An inverse join first matches edges and the specified palette. All surviving transports exchange sides, so both center palettes are then known. Undoing the outward word recovers the B trit from the edges and determines at most one core from the visible opposite colors. Every surviving word was checked in both models and merged into a separate copy of the b9eeac37 price shells. These are five new bits relative to that snapshot, representing two paired orbits. B03 was excluded separately.

| Stripe | Prior | With pack | Witness length for addition |
|---|---:|---:|---:|
| B04 and B06, each | 101 | 102 | 18 |
| B09, B0a and B0d, each | 1,296 | 1,297 | 16 |

[Cross-family counts](projected-intersection.json) · [Independent audit](projected-intersection-audit.log) · [Five solutions](projected-stripes.tsv) · [Price masks](stripe-plus-pack/global-checker-stripe-price-masks.json)

```sh
python3 -B followup/projected_intersection.py
python3 -B followup/projected_intersection_audit.py
python3 -B followup/projected_stripes.py
python3 -B "$FTO_DIR/lower/h200/global_checker_stripe_price_masks.py" followup/B-selected-positive.tsv --extra followup/projected-stripes.tsv --output-dir followup/stripe-plus-pack
```

## One literal center-pair fiber

For Constructive's target in `upper/construct23/fiber12-input.txt`, I intersected the existing variable-head catalog with the exact 24 center colors. There are 7,386 matching signatures. After merging equal edge cosets and fixed corner actions, 7,219 disjoint blocks of 81 give **584,739** distinct states through 21 turns. These include **all 162** states from the separate 15-anchor ProjectedPalette preflight. The combined banks leave **2,759,048,631,261** of the 2,759,049,216,000 legal states unaccounted for in this one fiber.

Two tests matched for every signature. One inverted the stored 12-site permutation on the opposite center colors. The other undid the representative word directly and looked up the resulting colors in the injective 11,520-entry B core table. I reconstructed and deduplicated every matching block's 81 sticker states, checked all center strings and length limits, and replayed one witness per block and all 162 anchor witnesses in both models. This is a native count restricted to the two fixed catalogs, with no paired expansion or distance exclusions. It supports stopping this avenue as a way to supply a full fiber.

Run `python3 -B followup/projected_fiber12.py` with the existing pack and Constructive export. [Result](projected-fiber12.json)
