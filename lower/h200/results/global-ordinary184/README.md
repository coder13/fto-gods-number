# Fixed B, ordinary 184 development draws

Run from lower/h200. W points to the coordinator's frozen wave184 folder.
The scan can run independently with the local ordinary.tsv and no output argument.
The optional export compares the coordinator's ordinary.cert after replay.

    python3 -B global_checker_ordinary184.py "$W/ordinary.tsv" /tmp/ordinary184-global.tsv
    python3 -B global_checker_ordinary_overlap.py "$W" /tmp/ordinary184-global.tsv /tmp/inc.tsv
    cmp /tmp/inc.tsv results/global-ordinary184/increment.tsv
    python3 -B global_checker_ordinary_swap.py
    python3 -B global_checker_ordinary_bundle.py /tmp/bundles.tsv
    python3 -B global_checker_pair8.py

An arrival row is draw, base-4 X integer, local complete flag, initial frame,
forward native scramble in hex, resulting 60-site state and normalized state.
Use every row of each (draw,X) together. The coordinate fixes edge and inactive
centres, and resets corners by the unique zero-edge B action, carrying active
centres along. B acts freely by edge and corner coordinates. Hence different
normalized keys in these distinct Y draws are disjoint before any further
symmetry quotient. All 3,867 retained arrivals passed both puzzle replays.
The masks and counts are native computations, not a Lean census.

For each prepended scramble of length 0–3 without consecutive same faces,
undo its edge conjugation on the directed signature. Use one literal BFS
representative with A offset per remaining signature. Align the inactive
palette by all A zero-edge transporters and charge the actual A distance.
Rotate back to a solved frame without charging the final B offset. If the
aligned arrival y satisfies yG=z, the target zh needs B action Gh.
For two arrivals compare the second ball in the first's coordinates by
G2 inv(G1), translating both trits and corner permutations. Missing targets
are exactly all untouched keys plus the intersection of the complement
masks at each touched key, within this producer.

202,869 routes, 5,280 offers. Multiplicity 0/1/2/3/4+ across 23,654,400 keys
is 23,650,566 / 3,801 / 33 / 0 / 0. Cheapest alone covers 2,533,133,898
positions and 76 blocks. Second arrivals add 1,684,916 and four blocks.
22,069,858,909,186 remain. One local CPU run took 7.06s including setup,
export and replay of the 20 matching ordinary heads. No held-out draws.

Eight touched keys already closed in ordinary.cert, 36 eligible incomplete,
3,790 outside that eligibility set. Of 80 local closures, one already in
ordinary.cert and one in late.cert. The 78 additional keys span 39 draws
(66 excluding our two strongest draws, 76 excluding 41 and 42). The
72,783,360 positions are relative to complete blocks alone. Existing partial
coverage, historical pools and other symmetry images are not subtracted.
No extrapolation to the whole puzzle.

SHA256 ordinary.cert d9c3d1f0c721dc59b81a8fce90cddaac1e86f096f688e07171163f929372d886
and late.cert 4aa02e3fde9c16e0ae972e16719851a2ab4d383950a004b4a1920783f10e917c.
Uncompressed arrivals a4543c50adf8d0cc199a9e69ba838aa5ed886d69869a26661a466d54f42bc5ed.
increment.tsv c6eda77e30b810dcdd2001e2d3975057e6e718424676762e3fd40f00a1b86b23.

## Attempts to concentrate arrivals

Right-coset replacement through six turns (one plus five, ordered opposite
moves, stripping trailing B where possible) produced zero fresh nonnested
helpers on 3,754 locally incomplete keys. Planted 3462 versus 4362 passed.
About 10.36s CPU. This tests a restricted terminal move language only.

bundles.tsv gives common prefix allowance, forward scramble and inverse
relative B shift. A zero-edge subgroup of size 36 survives conjugation by
turn 0. Two sample cosets admit 18 or 33 equal-price entries with 8 turns
left after the common prefix. Both cover the full B group by exact masks.
Allow the three commuting trit choices as well and both have a cheaper
entry and zero gaps at H a H cost 16. Neither intersects the 681 exceptions.
The common prefix preserves the labelled identities. These are controls
only. The pair8 test is also just a small control for the earlier triple bound.

## Two interruptions

    python3 -B global_checker_ordinary_bundle.py /tmp/double.tsv --double
    cmp /tmp/double.tsv results/global-ordinary184/double.tsv
    python3 -B global_checker_ordinary_double.py /tmp/double.tsv
    python3 -B global_checker_ordinary_translate.py /tmp/double.tsv

For M = 039, intersect B with M B M inverse on labelled permutations.
The 36 core elements give 17 choices costing seven for one selected coset.
Each row gives the prefix allowance 5, a ten-turn scramble ending in M,
and the labelled right correction to the same reference action. Translate
the final radius-eight ball by each correction. Their union fills all
11,520 corner rows × 81 trits. Any common opening of length ≤5 works.

For comparison, exhaust middle patterns empty, A, AA and ABA (all signs),
with arbitrary B elements on both sides. For each middle W, solve h M = W b
on the two independent supports of the B group. Their Cartesian product
gives all such h. For reference left element L, the candidate head is
L h inverse followed by W. Only 039 and 972 match, each with 36 choices.
With a five-turn common opening charged separately the 72 costs are
15×27, 16×32 and 17×13. This excludes cheaper decompositions only with
the opening fixed, no seam reductions, and labelled equality modulo B.
It does not exclude cheaper visible-state arrivals or arbitrary openings.

Normalize each block by transporting its edge to the first edge of its
directed signature via the unique trit and rotation, then reset corners
with the zero-edge B core. For locally ordered openings through length
four and length five ending in A, distinct blocks by shortest tested
opening are 1,16,206,2640,33845,215842. Total 252,550 blocks or
235,659,456,000 position classes modulo rotations. This is internal to the
template. Zero hits in the 64 ordinary draws. No historical novelty or
Lean claim. Native local timings roughly 2s for bundle selection, 0.73s
for the middle test and 0.85s for translated keys, excluding interpreter
startup. The failed ordinary targeting test argues against scaling blindly.
