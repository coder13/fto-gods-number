# Eight neighbouring active palettes under one shared lookup

From lower/h200

    python3 -B global_checker_complete3_panel.py /tmp/panel039.tsv
    gzip -dc results/global-reverse3/panel.tsv.gz | cmp /tmp/panel039.tsv -
    python3 -B global_checker_reverse3_proof.py /tmp/panel039.tsv /tmp/Panel039.lean
    cd ../../lean
    lake env lean -j1 /tmp/Panel039.lean

Same 120 projected forward routes, 3,240 offset allocations and 14,509,269
three-run probes as the original six-turn test. This time retain the
permutation on the far side of the omitted run, then apply it to each
requested palette. The group and the shorter-run choices are shared.
Every recovered solution is replayed in both models, including the 4,635
original direct control states (no control credit). The eight neighbours
are ordered by triples of sites 36,39,42,51 and shifts one then two.
Each has 11,520 possible corners. Zero rows count projected source
routes without a hit after testing all their offsets, out of 120.

| Neighbour | Direct | Prior retained | Added | Zero rows |
|---|---:|---:|---:|---:|
| 1 | 4716 | 3105 | 1611 | 1 |
| 2 | 4473 | 2847 | 1626 | 1 |
| 3 | 4681 | 3002 | 1679 | 0 |
| 4 | 4598 | 2984 | 1614 | 0 |
| 5 | 4748 | 3080 | 1668 | 0 |
| 6 | 4442 | 2864 | 1578 | 1 |
| 7 | 4510 | 2875 | 1635 | 1 |
| 8 | 4591 | 2952 | 1639 | 0 |

All 23,709 earlier concrete witnesses recovered by state. 36,759 of
92,160 direct states covered, leaving 55,401 holes. No complete neighbour.
Deduplication is by full native state within this panel, not global or
symmetry-class novelty. The seven-turn and four-interruption repairs of
the original body have not been applied to these neighbours.

One local run, 9.153s cold including prior read, compile (combined 0.691s),
process launch and input, native setup (0.090s), native scan (3.565s),
physical replay, checks and write. The scan amortizes to 0.396s per
requested body including control. Cold cost per noncontrol body 1.144s.
Reuses the existing 2.74s forward projection. Separate Lean replay for
13,050 new rows took 18.82s. Kernel axioms propext, Classical.choice,
Quot.sound. Uncompressed TSV SHA256
68dc434f181d57e92e79cecd0830445443057a2a7836ac52512c65637b80833e.
Lean SHA256 70ed3b5403b226bae1397b56d218f3d516ce842ac550a4cf4b64696e0390ae9b.
The single-body default rerun still emitted a byte-identical extra ledger.

## Seven-turn forward reuse

    python3 -B global_checker_complete3_panel.py /tmp/new.tsv --seven
    gzip -dc results/global-reverse3/seven/panel.tsv.gz | cmp /tmp/new.tsv -
    split -l 12500 /tmp/new.tsv /tmp/new-part-

Apply global_checker_reverse3_proof.py separately to aa, ab, ac as
above. Uncompressed SHA256
471498b60af820de9931f57c4ef71de6187ea8fd5ce4d739d3b03a95314c2932.
Three single-thread Lean runs took 19.51, 17.88 and 14.00 seconds.
All passed with the same standard axioms.

The 2,068 forward sources give 52,469,626 shared probes. The control
reproduces 7,991 direct hits. Results below are exact on each neighbour.

| Neighbour | Seven alone | Overlap with six | Added | Zero rows |
|---|---:|---:|---:|---:|
| 1 | 8162 | 3653 | 4509 | 168 |
| 2 | 7882 | 3381 | 4501 | 193 |
| 3 | 8054 | 3570 | 4484 | 172 |
| 4 | 8024 | 3502 | 4522 | 166 |
| 5 | 8112 | 3704 | 4408 | 186 |
| 6 | 7998 | 3378 | 4620 | 191 |
| 7 | 8093 | 3503 | 4590 | 186 |
| 8 | 7985 | 3501 | 4484 | 201 |

28,192 overlaps, 36,118 additions, 72,877/92,160 combined and 19,283
unresolved. 1,463 of 16,544 neighbour-source pairs returned zero rows.
Cold 27.623s including 0.621s prep, 0.081s native setup, 14.693s scan,
communication, dual replay and write. Native amortized scan 1.633s
per body including control. Cold per neighbour 3.453s, about 1,308
new rows/s compared with 1,426 for the six-turn increment. Different
prior unions and workload sizes. Both exclude frozen projection generation
and separate Lean time. No extrapolation to independent stripes.

Run python3 -B global_checker_panel_gaps.py to compare fixed-site corner
sets. The seven-only scan misses 36,759 − 28,192 = 8,567 earlier hits.
The union leaves 2,295 / 2,546 / 2,355 / 2,400 / 2,364 / 2,458 / 2,420 /
2,445 holes. Of 11,520 corner arrangements, counts missing in exactly
0 through 8 neighbours are 2664,3221,2738,1624,811,333,102,23,4.
Pairwise intersections of holes range from 577 to 691. No nonidentity
paired symmetry carries a panel body to any of these eight bodies.
This compares identical physical corner coordinates, without identifying
different centre choices. Reverse projection depends on both edge and
inactive palette. The measured ~8s forward seven projection including
compilation is shared across this panel only. Unrelated stripes can reuse
the forward index in principle, but a new reverse traversal is required
by this implementation.

## Reciprocal palette join

Fix a projected inverse route with frame j. Its edge action fixes the
edge of the inverse scramble from solved. With active colours temporarily
set to those of frame j, select the unique paired symmetry carrying the
body to the control and preserving the two site palettes. Pull each target
back through that symmetry. Its inactive palette equals that of frame j.
Its active palette must be played through the opening before lookup.
The required final active palette is solved. This avoids treating an
interchangeable colour as a labelled permutation. The join now shares the
left permutation, applying it to nine separate starts. For a match w,
reconstruct solved played by inverse(w), apply the paired symmetry, and
replay the conjugated solution on the exact 60-site target and 72 stickers.

    python3 -B global_checker_reciprocal_panel.py /tmp/recip6.tsv
    python3 -B global_checker_reciprocal_panel.py /tmp/recip7.tsv --seven
    python3 -B global_checker_reciprocal_gaps.py /tmp/recip-left.txt
    for n in 6 7; do
      gzip -dc results/global-reverse3/reciprocal$n.tsv.gz | cmp - /tmp/recip$n.tsv
      python3 -B global_checker_reverse3_proof.py /tmp/recip$n.tsv /tmp/Recip$n.lean
      (cd ../../lean && lake env lean -j1 /tmp/Recip$n.lean)
    done

Control reproduced 1,570 and 6,427 respectively. Native scans 2.80 and
15.39 seconds. Timed stages 5.58 and 25.21 seconds including compile,
join and dual replay, excluding imports/forward inventory loading,
previously generated inverse projections and Lean. Both packed Lean checks
passed separately (propext, Classical.choice, Quot.sound). Native set
accounting and scheduling remain outside these concrete kernel checks.

| Opening | Raw with control | Fresh after all previous | Remaining |
|---|---:|---:|---:|
| Six | 26,407 | 2,129 | 17,154 |
| Seven | 124,137 | 7,974 | 9,180 |

Fixed panel union 82,980/92,160. The imported panel audit verifies
only identity maps any panel body back into the panel under all 576
actions, so no two remaining states share a symmetry class. No external
overlap claim. Missing per neighbour 1092,1232,1080,1148,1052,1245,1115,1216.
Corner multiplicities missing in exactly 0 through 8 neighbours are
5727,3438,1586,557,172,30,9,1,0. No new complete bodies.
Uncompressed reciprocal-left.txt SHA256
e988fb48bee65a4aacf3ba7db15fe7f3edd0192d7bdd1235f1dc268c22b2f176.
