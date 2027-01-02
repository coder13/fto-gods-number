# Six-turn transfer from the fixed-edge palette atlas

The source is the 262-recipe atlas at literal edge
`201b18231c1d1e1f1a212219`. The target consists of the five pinned
stripes B04, B06, B09, B0a and B0d. This test allows every paired
symmetry, every physical B core in each recipe, and any six-turn
suffix. Prices add the source word and six suffix turns.

The edge-only 3+4 meet establishes minimum projected distance six
for every target from the source edge orbit. The full 3+3 word join
then pulls the selected target colors back through the suffix and
symmetry. B04 and B06 each have 36 distinct projected route keys,
all requiring a source opposite palette. B09, B0a and B0d have no
compatible selected palette. Matching the required palettes to all
262 × 11,520 priced source-core choices gives 152 representations
per B04/B06 before the total-price cut. Their minimum additive price
is 24, and none meets 23. The two cheapest controls were replayed in
both models at their charged price.

There are no additions to the five pinned price masks at 23 from this
specific transfer. This is an additive-price family veto. It does
not rule out a shorter word obtained by reducing a seam, other
source words, other suffix lengths, or arbitrary solutions.

From `lower/h200` run

    python3 -B global_checker_atlas_edge_transfer_gate.py
    python3 -B global_checker_atlas_priced_transfer.py --execute

The second run checks all 92,160 core-generator arcs, all 262 recipe
bases and 524 literal source controls. It records the input hashes,
priced counts and two over-budget full-state controls under
`results/global-checker-atlas-*`. It takes about four seconds locally.
