# Reusing shared middle paths with alternative eight-turn openings

With D the external directed-validation directory, from lower/h200:

    p=results/global-reverse3/dense15/projected-refill/middle/heads
    c++ -O3 -std=c++17 global_checker_refill_scan.cpp -o /tmp/scan
    for arm in blind high distinct; do
        python3 -B global_checker_middle.py "$D" "$p/$arm.tsv" /tmp/scan --expand --$arm
    done
    python3 "$p/union.py" "$D"
    python3 -B global_checker_reverse3_proof.py "$p/union.tsv" /tmp/Heads.lean
    lean -j1 /tmp/Heads.lean

Starting from the same 809 projected cut coordinates, index normal
five-turn prefixes by edge and inactive palette. Pull each cut back
three turns and check the seam. Exclude literal original openings.
471266 candidates. Use up to twelve per coordinate. Blind sorts by
BLAKE2b digest, high sorts first by decreasing number of A turns,
then by the same digest. Distinct also skips equal actions on corners
and active palette relative to originals and earlier selections.
These site sets are invariant. With equal projected cut, undoing
openings that agree there gives the same output for every attached
suffix because the other sites have a fixed output by construction.
This equivalence does not rely on equal visible solved colours.

All use 35 endings, identical middles, and count only raw starts outside
the dense mask, union.tsv/eight.tsv/both8/both.tsv of projected-refill,
previous middle/more.tsv and the six named external inventories.
Blind and high each tested 3206925 products after merging exact cut
states. Blind found 289, high 465 (274 shared). Distinct found all
465 plus 11 with 2802634 products. Approximate stage totals from single
local runs 7.57/8.58/9.61 seconds respectively excluding imports, prior
bank creation, compilation and kernel. The extra selection work did not
pay for itself in elapsed time here. No unbiased population inference.

The union of 490 full states passed dual replay and a Lean 4.37.1 kernel
check (0.911s, propext/Classical.choice/Quot.sound). No family closed by
this batch plus the dense mask. No broader symmetry or novelty claim.
