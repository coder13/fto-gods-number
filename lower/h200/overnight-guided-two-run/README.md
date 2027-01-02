# Costed two-run coverage and edge-preserving transport

This local CPU investigation measures coverage of one fixed edge and one named center palette in the FTO 23-move project. The fixed bucket has 369,600 opposite palettes and 11,520 corner states per palette, or 4,257,792,000 states. The edge and fixed palette have trivial paired stabilizer in this bucket. Distinct cells here therefore represent distinct project classes within the bucket.

The results do not establish a complete named slice or a global God’s-number proof. No A40 completion time follows from them. The historical 4–5 month estimate still needs a coverage and ownership argument.

## Steps and findings

1. Freeze edge 22/0 from the earlier panel and named palette 0 in `batch-edge/manifest.json`. Enumerate all locally reduced base words from the 12 goal frames. Append the deterministic shortest edge bridge of at most three moves, then two priced checkerboard runs. The exact side BFS prices the runs and the packed ledger records the best tier for each opposite-palette/corner cell.
2. Depth seven covers 457,164,953 states within 23 moves. Depth eight covers 1,445,520,834, adding 988,355,881. It covers 410,361,416 within 22 and 93,629,838 within 21. Twelve depth-eight shards took 1,220.66 seconds in total, followed by about 83 seconds for merge, verification, comparison and palette statistics. Driver and hash overhead are additional. The worst palette has 2,819 of 11,520 states within 23. No palette is complete. See `batch-edge/d8-final-report.json`.
3. Transport each source through all 16 moves and the paired symmetries into the 24 named slices. The frozen source gives 122,661,509 distinct additional ≤23 classes at depth eight, with zero overlap with the source. The transport was checked on 32 held-out witnesses. See `transfer-union/`. The comparison with the named six-run panel is scoped to that panel.
4. Independently audit a selected depth-eight hole using a corner-driven join. It exhausted 12,626,298,252 canonical prefixes across the 12 frames in 506.14 native seconds, with no route in this restricted class. The unrestricted distance remains unknown. A planted six-turn control passed. See `batch-edge/restricted-hole-audit.json`.
5. Test every distinct physical bridge transformation of length at most three after base depth six. The edge census found 2,913 transformations and 37,702,959 edge/transform pairs. The full pilot adds 3,576,236 ≤23 states beyond depth eight. It took 63.36 seconds wall plus 61.34 seconds for verification, comparison and union. This route has poor marginal yield. See `bridge-alternatives/`.
6. Enumerate short physical words that fix the edge and named palette. The independent return search found 1,200 nonidentity maps of the free palette and corners. All used identity paired symmetry, so the underlying words fix the edge for every edge arrangement. Enumerating the physical edge kernel separately gives 2,401 full positional actions at length at most six. Filtering by the 24 named palettes yields 1,201 actions including identity for 20 palettes, 1,203 for two and 1,205 for two. Exactly 1,201 effective maps are common to all. See `return-transports/edge-kernel.json` and `palette-reuse.json`.
7. Price these maps against a source ledger with exact tiers ≤19, ≤18 and ≤17. A cost-4 return uses the same three tiers at destination ≤23, ≤22 and ≤21. Cost-5 uses ≤18 and ≤17 for destination ≤23 and ≤22. Cost-6 uses ≤17 for destination ≤23. Deduplicate against depth eight. The depth-six source adds 11,426,945 ≤23 states, 1,429,758 ≤22 and 213,175 ≤21. The depth-seven source adds 32,576,252, 4,324,606 and 624,836 respectively. Improvements to a lower tier include upgrades of previously covered cells. Neither run closes the selected hole or a full palette. See `union-corrected.json`, `union7.json` and the dual-replay reports.

The first transport report undercounted ≤22 and ≤21 by omitting upgrades of already covered cells. The corrected implementation asserts that all three gains match the union histogram. The ≤23 figure was unaffected.

## Reproduce

Run in a fresh copy of this directory inside `lower/h200` of the repository. Requirements are Python 3, a C++17 compiler and zlib. The frozen model is checked by SHA-256 during the build. The larger runs use roughly 2 GB of process memory and several GB of temporary disk. The scripts can overwrite generated files. No network or GPU is used.

```sh
./build.sh
./batch_exhaust model.bin batch-edge/body.hex 7 batch-edge/d7 batch-edge/d7.ledger.gz 2> batch-edge/d7.log
python3 -B batch-edge/verify.py batch-edge/d7 --ledger
python3 -B batch-edge/run_depth8.py
python3 -B batch-edge/finalize_depth8.py
python3 -B batch-edge/profile_palettes.py
python3 -B batch-edge/pick_hole.py
python3 -B batch-edge/audit_hole.py
python3 -B transfer-union/export.py
python3 -B transfer-union/heldout.py
transfer-union/union transfer-union batch-edge/d8-union.ledger.gz transfer-union/d8-union.json
```

The bounded alternate-bridge pilot follows once the depth-eight union exists.

```sh
bridge-alternatives/census model.bin batch-edge/body.hex 2> bridge-alternatives/census.json
bridge-alternatives/pilot model.bin batch-edge/body.hex 6 bridge-alternatives/d6 bridge-alternatives/d6.ledger.gz 0 12 2> bridge-alternatives/d6.log
python3 -B bridge-alternatives/finalize.py
```

A separate projection calculation enumerates all palette-preserving words through six and their edge actions. It computes a weighted closure using the remaining budget after an exact center-only lower bound. For the 24 named slices, one seed can reach at most 65,651 to 22,115,770 of the 239,500,800 edge buckets under this restricted route. Even ignoring free centers and corners, at least 11 to 3,649 seed edges per slice are needed, totaling 14,895 over the 24 slices. This is conditional on the product-space inventory and applies only to concatenations of these palette-preserving segments from seeds in the same named slice. It does not bound unrestricted routes. The independent Python audit replays all 2,401 edge-kernel witnesses and checks the projected generator sets through depth four. See `return-transports/center-edge-bound.json` and `projection-audit.json`.

The return-transport experiment supports source depths 6, 7 and 8, subject to the two-billion raw-transport and 600-second union limits.

```sh
python3 -B return-transports/run.py 6
python3 -B return-transports/run.py 7
```

The projection-only bound is reproduced separately.

```sh
python3 -B return-transports/export_palettes.py
return-transports/palette_transport model.bin return-transports/named-palettes.bin return-transports/edge-generators.bin 2> return-transports/palette-edge-transport.json
python3 -B return-transports/center_bound.py --distances-only
return-transports/edge_closure return-transports/edge-generators.bin return-transports/edge-budgets.bin 0 24 2> return-transports/edge-closure-bounded.jsonl
python3 -B return-transports/center_bound.py
python3 -B return-transports/audit_projection.py
```

`FTO_DEADLINE` can set a Unix-time deadline for the depth-eight shard runner and hole audit. The shard runner checks for at least 6 GiB free before starting a shard. Completed shards can be resumed. Generated ledgers are omitted from the repository. Compact reports, native source, sample witnesses and frozen inputs are included.

## Depth-seven transport and projected body search

The all-16-move, all-24-target depth-seven union was rerun against the saved ledger. It produced 39,148,053 distinct additional ≤23 states, including 9,430,206 ≤22, with no source overlap and no duplicate transported records. The per-target ≤23 range is 1,536,836–1,772,996. All 56 available transported witnesses passed both physical and native replay and packed membership checks. They span 19 targets and all 16 moves. The union took 6.34 seconds and 405 MiB peak resident memory on this Mac with existing inputs. Generating the held-out replay took 3.21 seconds. The original route export took 4.01 seconds. See `transfer-depth7-audit/`.

The body projection keeps the edge permutation and one named center palette, ignoring corners and the opposite centers. A meet-in-the-middle join enumerates short physical words in two halves, matches the center target and composes the edge action. At depth ten it found 32,485,778 distinct projected heads over 24 palettes in 29.20 seconds. A separate direct depth-seven search agreed on all 27,449 heads and their minimum costs. The depth-ten crosscheck also matched every depth-seven head. This is a projection count, not a full-state coverage count.

`body_extend` applies sequences of palette-preserving words of at most six moves to the projected heads, charging every move. Its default bounds are two billion transitions and 900 seconds per slice. Set `FTO_TRANSITION_CAP` and `FTO_SECONDS_CAP` to change them. A stopped result with `complete: false` is a lower bound on the reachable projection only. Other routes remain possible.

```sh
python3 -B transfer-union/heldout_all.py
transfer-union/union transfer-union batch-edge/d7.ledger.gz transfer-depth7-audit/union-all-audited.json transfer-depth7-audit/heldout.bin
python3 -B return-transports/export_palettes.py
return-transports/body_projection model.bin return-transports/named-palettes.bin 7 return-transports/body-heads7.bin return-transports/body-samples7.tsv 2> return-transports/body-projection7.jsonl
python3 -B return-transports/audit_heads.py --depth 7
return-transports/body_mitm model.bin return-transports/named-palettes.bin 5 5 return-transports/body-mitm10.bin 2> return-transports/body-mitm10.jsonl
python3 -B return-transports/compare_heads.py
return-transports/body_extend return-transports/body-mitm10.bin return-transports/edge-generators.bin 0 2> return-transports/body-extend10-s00.jsonl
```

The scripts that import the surrounding FTO project accept `FTO_PROJECT` as its `lower/h200` path. The source and compact evidence are included. Generated binary projections and ledgers are omitted.

## Costed kernel experiments

The frozen edge kernel contains 2,401 physical actions through six moves. For named palette 0, 1,201 preserve both the edge permutation and the named coloring. A deterministic Schreier calculation gives a group of order 2,759,049,216,000 on corners and opposite-center positions. The corner projection has order 11,520. The corner stabilizer is transitive on all 369,600 opposite colorings. Hence the unpriced orbit of one state contains all 4,257,792,000 states in this bucket. This permits arbitrarily many loops.

The costed pure-center experiment forms pairs of frozen actions with the same corner action. Its 985 distinct corner-fixing actions cost 10–12 moves. Weighted shortest paths reach all 369,600 opposite colorings from the fixed body's initial coloring, with a maximum cost of 34. Only 122,031 are within 23 moves of that coloring. The anchor's distance is excluded. This radius is not a uniform bound between arbitrary colorings. See `pure-centers.json` and the 110 dual-replayed sample paths.

A separate exhaustive three-loop test starts at the solved frame and uses the 1,201 actions preserving its named palette. Its 1,732,323,601 paths yield 187,660,582 distinct states within 18 moves, 2,554,065 within 15, and 656,357 within 12. The packed count was independently recounted and 14 sampled paths were dual-replayed. This is one solved bucket, and its yield cannot be applied to every named slice. See `kernel-three.json`.

The following commands reproduce these experiments after generating the frozen kernel and named palettes with `return-transports/run.py 7`. The first four commands use named palette 0. The final three use the solved frame.

```sh
python3 -B return-transports/kernel_orbit.py 0
python3 -B return-transports/export_pure_centers.py
return-transports/pure_centers return-transports/pure-centers.tsv return-transports/pure-centers.json return-transports/pure-center-witnesses.tsv
python3 -B return-transports/verify_pure_centers.py
return-transports/kernel_three model.bin return-transports/edge-kernel.tsv return-transports/kernel-three-samples.tsv 2> return-transports/kernel-three.json
return-transports/export_corner_ids model.bin return-transports/kernel-corner-ids.bin
python3 -B return-transports/verify_kernel_three.py
```

The depth-ten body projection also had 48 physical witnesses dual-replayed, two per named palette. For named palette 0 its charged projection closure reaches 239,500,579 of 239,500,800 edge permutations within 23 moves. This omits corners and opposite centers. Depth-seven projection closure results for all 24 palettes are in `body-extensions7.json`. To regenerate a chosen slice, run `body_extend` with the head and generator files as shown above. The depth-ten slice-0 run used `FTO_TRANSITION_CAP=12000000000` and finished in 140.04 seconds. The 221 projected holes do not establish any full-state lower bound.

The fixed edge and named palette 0 do not occur in the exhaustive depth-ten projection census. Every arrival at this bucket therefore costs at least 11 moves. For the restricted route that then uses the frozen edge-kernel loops, at most 12 moves remain. Enumerating their products gives 712,217 distinct positional actions, an upper bound on full states per arrival seed. At least 5,979 distinct seeds would be needed to cover this bucket even with no overlap. This is a necessary bound for that route and bucket only. See `kernel-ball-bound.json`.

```sh
python3 -B return-transports/kernel_ball_bound.py
python3 -B return-transports/sample_heads.py
return-transports/body_witness model.bin return-transports/named-palettes.bin return-transports/body-targets10.tsv return-transports/body-witnesses10.tsv 2> return-transports/body-witness10.json
python3 -B return-transports/verify_body_witness.py
```

The costed depth-eight palette-preserving transport adds 81,531,623 distinct states ≤23, 10,856,685 ≤22, and 1,490,996 ≤21 to the depth-eight baseline in the fixed bucket. The union took 36.74 seconds, following 1,323.4 seconds of source generation and 38.30 seconds of source audit. No palette became complete. See `union8.json`, `cheap8.audit.json`, and `verification8.json`.

## Limits

A verified route gives an upper bound on the distance of that state. Missing cells in these restricted constructions do not establish a lower bound on unrestricted distance. The transport maps are reusable across edges, but the source banks and overlap may vary substantially. Full-slice coverage, other edge buckets, the 23-move universal proof and end-to-end hardware time remain open.

## Destination-local corrections after one move

The [all-palette capacity calculation](return-transports/kernel-ball-all.json)
checks the fixed edge against all 24 named palettes. A depth-ten projection
excludes direct arrival in each bucket through ten moves. A route that first
arrives there and then uses only the frozen edge-identity generators preserving
that palette has at most twelve moves left. Its costed action ball contains
712,217–721,665 distinct positional actions per palette. Covering all
4,257,792,000 states in a bucket therefore requires at least 5,900–5,979
arrival seeds, even with perfect nonoverlap. Other routes remain possible.

A separate [post-transport test](return-transports/post-transport8.json) starts
from the existing cheap8 source bank, takes one of the 16 moves, normalizes
to one of the 24 named targets and applies a destination-local
edge-identity word of cost four or five. Every move is charged. Against the
previously transported source union, 9,050,160 records give 9,048,085 new
distinct fixed-frame states within 23, including 1,148,900 within 22.
The weakest target adds 335,580 within 23. No source-union overlap was found.
The native pass took 12.52 seconds, after a 65.96-second source-union rebuild
and the original 1,323-second source generation. The 64 held-out paths passed
both physical and native replay and packed membership checks. A separate
physical inverse-route audit found zero baseline hits on those 64 and
correctly recovered all 56 positive controls. It took 7.88 seconds.
This is a fixed-source, 24-target result. It establishes no global novelty,
complete slice, or end-to-end runtime.

With the depth-eight source ledger and route inputs already generated, run

```sh
python3 -B return-transports/kernel_ball_all.py
return-transports/union_stream model.bin return-transports/actions.tsv return-transports/cheap8.ledger.gz batch-edge/d8-union.ledger.gz return-transports/cheap8.samples.tsv return-transports/transport-samples-stream.tsv return-transports/source-union8.ledger.gz
python3 -B return-transports/post_transport_samples.py
return-transports/post_transport transfer-union return-transports/named-palettes.bin return-transports/edge-kernel.tsv return-transports/cheap8.ledger.gz return-transports/source-union8.ledger.gz return-transports/post-transport8-heldout.bin > return-transports/post-transport8.json
python3 -B return-transports/audit_post_transport.py
```

The physical inverse-route audit also uses the saved
`transfer-depth7-audit/heldout.json` controls. The packed ledgers and generated
binaries are omitted from the repository.

The [edge-capacity audit](return-transports/transport-edge-capacity.json)
independently enumerates the physical images of one fixed source edge under
all 16 moves and 288 side-swapping normalizations. Each named target has the
same 4,608 possible edge images, out of 239,500,800. Even unlimited corrections
that fix the destination edge cannot enlarge this set. At least 51,975 source
edges are necessary per target for this particular one-move route, before
overlap and cost. Run `python3 -B return-transports/transport_edge_capacity.py`
after exporting the route tables.

### Random-source edge reach

The same 4,608 edge maps have form `x -> c x p` on even permutations of
twelve edges. The [collision calculation](return-transports/transport-collision.json)
counts equal-image pairs over all 239,500,800 even inputs using permutation
cycle types and conjugator parity. It finds 864/77 colliding map pairs on
average per input. Thus the average number of distinct images is between
4,596.779 and 4,608. The same mean bound applies to inverse images because the
maps are bijections. The implementation was checked against 1,024 independently
computed map pairs and 320 brute-force small-group cases.

For independent uniform source edges sampled with replacement, the
[optimistic edge-only envelope](return-transports/transport-collision-audit.json)
puts expected reach after 51,975 sources between 63.06% and 63.21% of edges.
This ignores center compatibility, move costs, and full-state coverage.
A deliberately selected source set can behave differently. These figures do
not establish a proof time.

```sh
python3 -B return-transports/transport_maps.py
return-transports/transport_collision return-transports/transport-edge-maps.bin > return-transports/transport-collision.json
python3 -B return-transports/transport_collision_check.py
```

### Center projections of the transport

Starting from named source palette 0, the one-move side-swap and a frozen
destination kernel of cost 0, 4 or 5 reach 183,900 of 369,600 opposite-center
palettes per named target. The [physical audit](return-transports/center-transport-audit.json)
agrees with the native census. This ignores source cost, edges and corners.

Allowing all 24 named source palettes and both normalization orientations
still leaves 48 opposite palettes missing in each of 18 named targets.
Six targets have a same-side route and no such center holes. The
[owner census](return-transports/center-source-cover.json) and
[independent audit](return-transports/center-source-audit.json) record the
864 missing target/palette pairs. The audit checks each hole by inverse
physical routes and fully enumerates one target's forward union. In the
current coordinate order the same 48 palettes occur in all 18 targets.

The holes have a compact coordinate description. Order the opposite faces as
in `S[1]` and the four colors as 36, 37, 38, 41, numbered 0 through 3. Append
the missing color to each three-color face row, requiring distinct colors in
each row. Write the resulting matrix as `M`. Set `k=M[0,0]`,
`A[i]=M[i,0] XOR k` and `B[j]=M[0,j] XOR k`. The palette is in the hole set
exactly when `A` and `B` are permutations, every entry equals
`k XOR A[i] XOR B[j]`, their permutation parities differ, and
`B` differs from `A` composed with the swap of 2 and 3. This equivalence was
checked on all 369,600 balanced palettes in these coordinates. It applies to
the restricted transport rule only.

```sh
python3 -B return-transports/center_transport_export.py
return-transports/center_transport return-transports/center-codes.bin return-transports/center-kernels.bin transfer-union/routes.bin > return-transports/center-transport.json
python3 -B return-transports/audit_center_transport.py
python3 -B return-transports/center_sources_export.py
return-transports/center_sources return-transports/center-codes.bin return-transports/center-kernels.bin return-transports/center-sources.bin return-transports/center-same-side.bin > return-transports/center-source-cover.json
python3 -B return-transports/audit_center_sources.py
```

The separate [two-pin projection test](return-transports/transport-pin-cosets.json)
found 2,592 of 8,712 two-point source cosets cover the edge-only projection
under the 4,608 maps. Each coset contains 1,814,400 even edge permutations.
This ignores opposite centers and corners, so it cannot overcome the
center obstruction above. The [identity-pin count](return-transports/transport-pin-cover.json)
records capped cases and should not be treated as a complete census.

```sh
return-transports/transport_pin_cover return-transports/transport-edge-maps.bin --cosets > return-transports/transport-pin-cosets.json
```

### Repairing the center projection

The two extra source palettes at ranks 2303 and 29 cover all 864 missing
target/palette pairs in the restricted center model. Ranks sort balanced
12-site colorings by their 24-bit, two-bits-per-site encoding with colors
39, 40, 42, 43 numbered 0 through 3. The exhaustive candidate scan finds
a maximum gain of 480 for any one source palette, so two are necessary
and sufficient for this projected repair. The [independent physical center
replay](return-transports/center-repair-audit.json) verifies every pair.
Its final segments cost one move for 96 pairs, five for 384, and six for
384. Thus the source states would need solutions within 22, 18 or 17
moves respectively. The [witness table](return-transports/center-repair-witnesses.tsv)
records the required source opposite palettes, moves, symmetries and kernels.
These are center-only routes. No source slice has been proved within those
budgets, and edges and corners are unrestricted in this calculation.

The [same-side-only experiment](return-transports/center-repair-sources.json)
requires 13 additional source palettes. Allowing the swap and correction
routes is what reduces the center-only repair to two.

```sh
python3 -B return-transports/center_repair_export.py
return-transports/center_repair return-transports/center-codes.bin return-transports/center-kernels.bin return-transports/center-repair-actions.bin return-transports/center-repair-holes.bin return-transports/center-repair-same.bin 90 > return-transports/center-repair.json
python3 -B return-transports/audit_center_repair.py
python3 -B return-transports/center_repair_sources.py
```

### Move-word capacity and a cheaper center repair

A dynamic program counts all locally canonical words from the twelve goal
frames, projected onto the named center side. It excludes consecutive moves
on the same face and descending adjacent commuting faces. A shortest word
can always be chosen with these restrictions. Counting words therefore
bounds the number of distinct full states from above.

The [word bound](return-transports/center-word-bound.json) shows that through
20 moves the largest count for any of the 369,600 balanced named-side palettes
is 78.41% of the 1,019,744,590,233,600,000 states in a fixed side slice.
Thus no entire such slice can be solved within 20 moves. At 21 the count
exceeds the slice population for every palette, so this argument gives no
exclusion at 21. The [independent audit](return-transports/center-word-audit.json)
physically enumerates words through four and checks total automaton counts
through 22.

A cheaper [center repair](return-transports/center-repair-no-kernel-audit.json)
uses source ranks 2646 and 3258 with no destination correction. All 864
missing target/palette pairs have a physically replayed one-move center
route. The exhaustive candidate scan found a maximum gain of 432 per source,
so two sources are minimal in this restricted projection. This requires the
source fibers within 22 moves. It does not show that they can be solved within
22, or cover their edges and corners.

The earlier 0/4/5-kernel repair at ranks 2303 and 29 is weaker. Its rank-29
assignment requires 288 complete opposite-center fibers within 17 moves.
These contain 794,606,174,208,000 full states, while the canonical-word count
for that source side through 17 is only 340,607,474,340,897. The fixed
assignment cannot supply all those states, even before duplicate words.

```sh
python3 -B return-transports/center_word_bound_export.py
return-transports/center_word_bound return-transports/center-codes.bin return-transports/center-word-input.bin > return-transports/center-word-bound.json
python3 -B return-transports/audit_center_word_bound.py
return-transports/center_repair return-transports/center-codes.bin return-transports/center-kernels.bin return-transports/center-repair-actions.bin return-transports/center-repair-holes.bin return-transports/center-repair-same.bin 30 0 > return-transports/center-repair-no-kernel.json
python3 -B return-transports/audit_center_repair.py --no-kernel
```

The [control-distance audit](return-transports/control-palette-distance.json)
finds the nearest center projection of a symmetry image of the known
23-turn control to each named palette and the two new palettes. Rank 2646 is
six moves away and rank 3258 five. Thus their slices contain states requiring
at least 17 and 18 moves respectively, conditional on the control's native
depth-22 exclusion. These lower bounds do not establish a 22-turn upper bound.
The audit physically replays each constructed full state and its solution.

```sh
python3 -B return-transports/control_palette_distance.py
```

### Two-move center-fiber alternatives

The [whole-side census](return-transports/center-two-move-cover.json)
finds two source palettes, ranks 2303 and 29, covering the 864 missing
center pairs with at most two moves and no destination kernels. A full
proof for each source slice within 21 moves would suffice. The
[physical replay](return-transports/center-two-move-audit.json) checks all
864 routes. A [mixed alternative](return-transports/center-mixed-move-audit.json)
uses rank 2303 at 21 and rank 3258 at 22. These are unproved full-state
obligations.

The [fixed-pair cover](return-transports/fiber-two-move-cover.json) has an
exact minimum of 616 source fibers when any center pair and at most two
moves are allowed. The 248-edge matching reaches the connected-component
upper bound. It covers 496 targets with 248 source fibers at budget 21,
leaving 368 direct targets at budget 23. The
[direct-digit audit](return-transports/fiber-two-move-direct-audit.json)
checks all 194,400 projected routes under all 576 symmetries. The
[physical replay](return-transports/fiber-two-move-replay.json) checks the
selected routes and inverses. This does not prove any source fiber or
establish a full-search runtime. Reproduction commands and the chronology
are in [the research log](../../../docs/GOD-NUMBER-RESEARCH-CHRONOLOGY.md#11-price-the-missing-center-fibers).
